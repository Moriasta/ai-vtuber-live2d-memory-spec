import json
import os
import re


class LLM:
    def __init__(self):
        self.model = os.getenv("LLM_MODEL", "qwen2.5:7b")
        from openai import OpenAI
        self.client = OpenAI(
            base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
            api_key=os.getenv("LLM_API_KEY", "ollama"),
        )

    def stream(self, messages):
        resp = self.client.chat.completions.create(model=self.model, messages=messages, stream=True)
        for chunk in resp:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def complete(self, messages):
        resp = self.client.chat.completions.create(model=self.model, messages=messages)
        return resp.choices[0].message.content or ""


class MockLLM:
    model = "mock"

    def stream(self, messages):
        user = messages[-1]["content"].split("\n\n（")[0]
        reply = f"[happy] 收到！你說「{user[:20]}」。[nod] 還想聊什麼？"
        for i in range(0, len(reply), 4):
            yield reply[i:i + 4]

    def complete(self, messages):
        prompt = messages[-1]["content"]
        if "請摘要" in prompt:
            return "使用者和角色閒聊，分享了一些個人偏好。"
        m = re.search(r"使用者訊息：(.*)", prompt)
        text = m.group(1).strip() if m else ""
        facts = []
        if text.endswith(("嗎", "？", "?")):
            text = ""
        if "不吃" in text or "喜歡" in text or "生日" in text or "搬" in text:
            entity = "飲食" if "吃" in text else "生日" if "生日" in text else "住處" if "搬" in text else "喜好"
            facts.append({"content": text, "entity": entity, "importance": 0.7,
                          "explicit": "記住" in text, "supersedes": None})
        return json.dumps({"facts": facts, "mood": "cheerful", "affection_delta": 1}, ensure_ascii=False)


def make_llm():
    return MockLLM() if os.getenv("LLM_MODEL") == "mock" else LLM()


def parse_json(text):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}
