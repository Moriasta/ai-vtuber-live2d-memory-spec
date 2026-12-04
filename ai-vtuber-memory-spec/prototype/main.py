import os
import queue
import sys
import threading
import time
import uuid
from datetime import datetime

from llm import make_llm, parse_json
from memory import Memory

TAGS = {
    "neutral": "平常、沒有特別情緒時",
    "happy": "開心、被稱讚、聊到喜歡的事",
    "sad": "聽到難過的事、道歉時",
    "angry": "被冒犯、假裝生氣開玩笑",
    "surprised": "聽到意外消息",
    "shy": "被稱讚或被調侃時",
    "thinking": "思考、回答困難問題前",
    "nod": "同意、回應對方（動作）",
    "shake": "否定、拒絕（動作）",
    "wave": "打招呼、道別（動作）",
}

PERSONA = """你是「小夜」，一個溫柔、有點愛開玩笑的 AI 虛擬角色。用自然口語回覆，每次 1～3 句。
不要編造使用者沒說過的事；不確定就問。"""

FORMAT = "在句子前加上表情或動作標籤，格式為 [標籤]，只能用以下標籤：\n" + "\n".join(f"- {k}：{v}" for k, v in TAGS.items())

EXTRACT = """從「使用者訊息」中萃取值得長期記住的事實（偏好、個人資訊、重要事件、狀態改變）。
只根據使用者說的話，不要推測，不要記錄角色說的內容。疑問句、閒聊或沒有新資訊就回傳空陣列。

現有相關記憶（id: 內容）：
{related}

只輸出 JSON：
{{"facts": [{{"content": "以「使用者…」開頭的簡短陳述", "entity": "主題或人名（簡短）", "importance": 0到1,
  "explicit": 使用者是否明確要求記住(true/false), "supersedes": 若此事實取代某筆現有記憶則填其 id，否則 null}}],
 "mood": "角色此刻心情（英文單字）", "affection_delta": -3到3的整數}}

角色剛才的回覆：{reply}
使用者訊息：{user}"""

SUMMARY = "請摘要以下對話的重點（3～5 句），只寫發生的事與使用者提到的資訊：\n\n{log}"


class TagParser:
    def __init__(self, on_tag):
        self.buf = ""
        self.on_tag = on_tag

    def feed(self, chunk):
        out = []
        for ch in chunk:
            if self.buf:
                self.buf += ch
                if ch == "]":
                    self._emit(self.buf[1:-1].strip().lower())
                    self.buf = ""
                elif len(self.buf) > 16:
                    out.append(self.buf)
                    self.buf = ""
            elif ch == "[":
                self.buf = ch
            else:
                out.append(ch)
        return "".join(out)

    def flush(self):
        rest, self.buf = self.buf, ""
        return rest

    def _emit(self, tag):
        self.on_tag(tag if tag in TAGS else "neutral")


class Writer(threading.Thread):
    def __init__(self, mem, llm):
        super().__init__(daemon=True)
        self.mem, self.llm, self.q = mem, llm, queue.Queue()

    def run(self):
        while True:
            job = self.q.get()
            if job is None:
                break
            try:
                self.process(*job)
            except Exception as e:
                print(f"\n[記憶寫入失敗] {e}", file=sys.stderr)
            self.q.task_done()

    def process(self, user, reply, last_tag):
        related = self.mem.related(user)
        rel_txt = "\n".join(f"{f['id']}: {f['content']}" for f in related) or "（無）"
        raw = self.llm.complete([{"role": "user", "content": EXTRACT.format(related=rel_txt, reply=reply, user=user)}])
        data = parse_json(raw)
        valid_ids = {f["id"] for f in related}
        for f in data.get("facts", []):
            content = str(f.get("content", "")).strip()
            if not content:
                continue
            sup = f.get("supersedes")
            sup = sup if isinstance(sup, int) and sup in valid_ids else None
            imp = min(1.0, max(0.0, float(f.get("importance", 0.5) or 0.5)))
            result = self.mem.write_fact(content, str(f.get("entity", "")).strip(), imp, bool(f.get("explicit")), sup)
            if DEBUG:
                print(f"\n  ↳ 記憶 [{result}] {content}")
        st = self.mem.state()
        delta = max(-3, min(3, int(data.get("affection_delta", 0) or 0)))
        st["affection"] = max(0, min(100, st["affection"] + delta))
        st["mood"] = data.get("mood") or st["mood"]
        st["current_expression"] = last_tag
        st["relationship_stage"] = stage(st["affection"])
        st["last_seen"] = datetime.now().isoformat(timespec="seconds")
        self.mem.save_state(st)


def stage(a):
    return "close" if a >= 80 else "friend" if a >= 60 else "acquaintance" if a >= 40 else "stranger"


def build_prompt(mem, history, user):
    st = mem.state()
    facts = mem.retrieve(user)
    summary = mem.last_summary()
    fact_txt = "\n".join(
        f"- ({datetime.fromtimestamp(f['created_at']):%Y-%m-%d}) {f['content']}" for f in facts) or "（無）"
    system = "\n\n".join([
        PERSONA,
        FORMAT,
        f"上次對話摘要：\n{summary or '（第一次見面）'}",
        f"關於使用者的記憶：\n{fact_txt}",
        f"目前狀態：心情 {st['mood']}、好感度 {st['affection']}、關係 {st['relationship_stage']}、上次表情 {st['current_expression']}",
    ])
    msgs = [{"role": "system", "content": system}, *history[-20:]]
    msgs.append({"role": "user", "content": user + "\n\n（記得用 [標籤] 格式）"})
    return msgs


def show(rows, title):
    print(f"\n— {title}（{len(rows)} 筆）—")
    for r in rows:
        print(f"  #{r['id']} [{r['entity'] or '-'}] {r['content']}  (conf {r['confidence']:.1f}, hits {r['hits']})")


def main():
    global DEBUG
    DEBUG = "--debug" in sys.argv
    mem, llm = Memory(), make_llm()
    mem.expire_pending()
    if mem.due_for_consolidation():
        merged, flagged = mem.consolidate()
        if merged or flagged:
            print(f"[整併] 合併 {merged} 筆重複記憶，發現 {flagged} 組可能矛盾（輸入 /conflicts 查看）")
    writer = Writer(mem, llm)
    writer.start()
    vts = None
    if "--vts" in sys.argv:
        from vts import VTS
        vts = VTS(list(TAGS), os.getenv("VTS_URL", "ws://localhost:8001"))
        vts.start()
        vts.ready.wait(70)
    session = uuid.uuid4().hex[:8]
    history = []

    st = mem.state()
    print(f"模型：{llm.model}　輸入 /help 看指令")
    print(f"[表情 → {st['current_expression']}]（接續上次）\n")

    while True:
        try:
            user = input("你：").strip()
        except (EOFError, KeyboardInterrupt):
            user = "/quit"
        if not user:
            continue
        if user == "/help":
            print("/mem 長期記憶　/pending 暫存區　/history 已被取代的記憶　/state 核心狀態　/consolidate 整併　/conflicts 矛盾　/hotkeys VTS 對應　/quit 結束")
            continue
        if user == "/consolidate":
            merged, flagged = mem.consolidate()
            print(f"合併 {merged} 筆重複記憶，新增 {flagged} 組可能矛盾"); continue
        if user == "/conflicts":
            rows = mem.open_conflicts()
            print(f"\n— 待確認的矛盾（{len(rows)} 組）—")
            for r in rows:
                print(f"  [{r['id']}] #{r['a_id']} {r['a_text']}\n       #{r['b_id']} {r['b_text']}")
            if rows:
                print("用 /resolve 組號 要保留的記憶編號（填 0 表示兩筆都保留）")
            continue
        if user.startswith("/resolve"):
            parts = user.split()
            ok = len(parts) == 3 and parts[1].isdigit() and parts[2].isdigit() and mem.resolve(int(parts[1]), int(parts[2]))
            print("已處理（被取代的記憶仍保留在 /history）" if ok else "格式：/resolve 組號 記憶編號")
            continue
        if user == "/hotkeys":
            if vts and not vts.error:
                print(f"VTS 熱鍵：{vts.hotkeys}\n標籤對應：{vts.mapping}\n（修改 data/vts_hotkeys.json 後重啟生效）")
            else:
                print("未連線 VTube Studio（啟動時加 --vts）")
            continue
        if user == "/mem":
            show(mem.dump("fact"), "長期記憶"); continue
        if user == "/pending":
            show(mem.dump("pending"), "暫存區（尚未確認）"); continue
        if user == "/history":
            show(mem.dump("history"), "已被取代"); continue
        if user == "/state":
            print(mem.state()); continue
        if user == "/quit":
            break

        last = ["neutral"]

        def on_tag(tag):
            last[0] = tag
            print(f"〔{tag}〕", end="", flush=True)
            if vts:
                vts.trigger(tag)

        parser = TagParser(on_tag)
        print("小夜：", end="", flush=True)
        reply = ""
        t0 = time.time()
        for chunk in llm.stream(build_prompt(mem, history, user)):
            reply += chunk
            print(parser.feed(chunk), end="", flush=True)
        print(parser.flush())
        if DEBUG:
            print(f"  （{time.time() - t0:.1f}s）")

        mem.log(session, "user", user)
        mem.log(session, "assistant", reply)
        history += [{"role": "user", "content": user}, {"role": "assistant", "content": reply}]
        writer.q.put((user, reply, last[0]))

    print("\n整理記憶中…")
    writer.q.join()
    log = mem.session_messages(session)
    if log:
        text = "\n".join(f"{m['role']}: {m['content']}" for m in log)
        summary = llm.complete([{"role": "user", "content": SUMMARY.format(log=text)}])
        mem.add_summary(session, summary.strip(), mem.state())
    writer.q.put(None)
    if vts:
        vts.stop()
        vts.join(3)
    print("掰掰！")


DEBUG = False

if __name__ == "__main__":
    main()
