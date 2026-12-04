import json
import queue
import threading
from pathlib import Path

from websockets.sync.client import connect

PLUGIN = "AI Memory VTuber"
DEVELOPER = "ai-vtuber-spec"


class VTS(threading.Thread):
    def __init__(self, tags, url="ws://localhost:8001", data="data"):
        super().__init__(daemon=True)
        self.tags, self.url = tags, url
        self.token_file = Path(data) / "vts_token.txt"
        self.map_file = Path(data) / "vts_hotkeys.json"
        self.q = queue.Queue()
        self.ready = threading.Event()
        self.hotkeys = []
        self.mapping = {}
        self.error = None
        self.ws = None
        self._rid = 0

    def req(self, msg_type, data=None):
        self._rid += 1
        self.ws.send(json.dumps({
            "apiName": "VTubeStudioPublicAPI", "apiVersion": "1.0",
            "requestID": f"r{self._rid}", "messageType": msg_type, "data": data or {}}))
        resp = json.loads(self.ws.recv(timeout=60))
        if resp.get("messageType") == "APIError":
            raise RuntimeError(resp["data"].get("message", "APIError"))
        return resp["data"]

    def auth(self):
        token = self.token_file.read_text().strip() if self.token_file.exists() else ""
        if token:
            ok = self.req("AuthenticationRequest", {
                "pluginName": PLUGIN, "pluginDeveloper": DEVELOPER, "authenticationToken": token})
            if ok.get("authenticated"):
                return
        print("\n[VTS] 請在 VTube Studio 視窗按「Allow」允許外掛連線…")
        token = self.req("AuthenticationTokenRequest", {"pluginName": PLUGIN, "pluginDeveloper": DEVELOPER})["authenticationToken"]
        self.token_file.write_text(token)
        ok = self.req("AuthenticationRequest", {
            "pluginName": PLUGIN, "pluginDeveloper": DEVELOPER, "authenticationToken": token})
        if not ok.get("authenticated"):
            raise RuntimeError(ok.get("reason", "驗證失敗"))

    def load_hotkeys(self):
        data = self.req("HotkeysInCurrentModelRequest")
        self.hotkeys = [h["name"] for h in data.get("availableHotkeys", []) if h.get("name")]
        lower = {h.lower(): h for h in self.hotkeys}
        saved = json.loads(self.map_file.read_text(encoding="utf-8")) if self.map_file.exists() else {}
        self.mapping = {t: saved.get(t) or lower.get(t, "") for t in self.tags}
        self.map_file.write_text(json.dumps(self.mapping, ensure_ascii=False, indent=2), encoding="utf-8")
        return data.get("modelName", "?")

    def run(self):
        try:
            with connect(self.url, open_timeout=3) as ws:
                self.ws = ws
                self.auth()
                model = self.load_hotkeys()
                mapped = sum(1 for v in self.mapping.values() if v)
                print(f"\n[VTS] 已連線：{model}，{len(self.hotkeys)} 個熱鍵，{mapped} 個標籤已對應")
                self.ready.set()
                while True:
                    tag = self.q.get()
                    if tag is None:
                        break
                    hk = self.mapping.get(tag)
                    if hk:
                        self.req("HotkeyTriggerRequest", {"hotkeyID": hk})
        except Exception as e:
            self.error = e
            print(f"\n[VTS] 無法使用：{e}（對話照常進行）")
            self.ready.set()

    def trigger(self, tag):
        if self.ready.is_set() and not self.error:
            self.q.put(tag)

    def stop(self):
        self.q.put(None)
