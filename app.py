from __future__ import annotations

import argparse
import json
import os
import random
import re
import urllib.error
import urllib.request
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"

SCENE_BANK = {
    "拒绝别人": [
        {
            "tag": "边界练习",
            "title": "临时求助怎么拒绝",
            "prompt": "朋友临时发来消息：我今晚真的来不及了，你能帮我把这份材料整理完吗？",
            "description": "你今天已经很累了，但又担心拒绝会显得不够朋友。请写一句你会回复的话。",
            "skill": "不讨好也能礼貌",
        },
        {
            "tag": "边界练习",
            "title": "拒绝周末加活",
            "prompt": "同学说：周末你应该没事吧？能不能顺手把展示 PPT 也做了？",
            "description": "你已经有自己的安排，不想被一句“顺手”带走整个周末。",
            "skill": "把自己的时间也算进去",
        },
        {
            "tag": "边界练习",
            "title": "不想借贵重物品",
            "prompt": "朋友想借你的相机去旅行，但你有点担心损坏，也不太愿意外借。",
            "description": "请写一句既不编理由、也不把话说死得很冲的回复。",
            "skill": "诚实拒绝不等于冷漠",
        },
        {
            "tag": "边界练习",
            "title": "拒绝临时聚会",
            "prompt": "群里有人喊你今晚出来聚餐，但你只想回家休息。",
            "description": "练习目标是简单说明状态，不陷入过度解释。",
            "skill": "少解释也能表达清楚",
        },
    ],
    "问老师问题": [
        {
            "tag": "提问练习",
            "title": "向老师问一个具体问题",
            "prompt": "老师讲完一道题后准备下课，你其实没听懂中间一步。",
            "description": "请写一句具体、礼貌、不自我否定的提问。",
            "skill": "把问题说小一点",
        },
        {
            "tag": "提问练习",
            "title": "课后问作业要求",
            "prompt": "作业说明里有一条要求你没看懂，但老师已经开始收拾电脑。",
            "description": "请写一句能快速定位问题、不过度打扰的提问。",
            "skill": "直接问关键点",
        },
        {
            "tag": "提问练习",
            "title": "承认没跟上",
            "prompt": "老师问大家有没有问题，全班安静，但你确实卡在概念定义上。",
            "description": "请写一句不贬低自己、只描述卡点的话。",
            "skill": "困难不等于丢脸",
        },
    ],
    "群里开口": [
        {
            "tag": "破冰练习",
            "title": "在群里发第一句话",
            "prompt": "小组群已经安静十分钟，大家都在等别人先开口。",
            "description": "请写一句能自然推动讨论、又不会给别人压力的开场。",
            "skill": "给沉默开一扇门",
        },
        {
            "tag": "破冰练习",
            "title": "提醒大家确认时间",
            "prompt": "明天要交小组作业，但群里还没人确认最后集合时间。",
            "description": "请写一句温和提醒，让事情开始往前走。",
            "skill": "把提醒说得不刺耳",
        },
        {
            "tag": "破冰练习",
            "title": "第一次发文件",
            "prompt": "你整理好了一版资料，想发到群里，但担心别人觉得你太主动。",
            "description": "请写一句自然地发出资料，并邀请大家补充。",
            "skill": "主动不等于冒犯",
        },
    ],
    "打招呼": [
        {
            "tag": "开场练习",
            "title": "和陌生同学打招呼",
            "prompt": "你和一位同学一起等电梯，对方也是你课程小组里的成员。",
            "description": "请写一句轻量、自然、不过度热情的招呼。",
            "skill": "轻轻开始就可以",
        },
        {
            "tag": "开场练习",
            "title": "活动签到处寒暄",
            "prompt": "你在活动签到处排队，前面的人刚好也拿着同一个学院的资料袋。",
            "description": "请写一句可以打开对话、又不显得查户口的开场。",
            "skill": "用共同场景开口",
        },
        {
            "tag": "开场练习",
            "title": "和新同桌说第一句",
            "prompt": "新课第一次分组，你和一个不认识的同学坐到了一起。",
            "description": "请写一句自然的第一句话，为后续合作留空间。",
            "skill": "让合作自然发生",
        },
    ],
    "表达不同意见": [
        {
            "tag": "观点练习",
            "title": "温和地表达不同意见",
            "prompt": "小组准备采用一个方案，但你发现它可能赶不上截止时间。",
            "description": "请写一句既承认对方想法、又能提出风险和建议的话。",
            "skill": "不同意也不等于敌对",
        },
        {
            "tag": "观点练习",
            "title": "提出更稳的备选方案",
            "prompt": "大家想做一个很炫的展示，但你担心技术实现会翻车。",
            "description": "请写一句不扫兴、但能把风险摆上桌面的表达。",
            "skill": "把风险说成共同问题",
        },
        {
            "tag": "观点练习",
            "title": "不同意朋友的建议",
            "prompt": "朋友给了你一个建议，但你觉得并不适合你。",
            "description": "请写一句感谢对方，同时表达自己会换个方式试试。",
            "skill": "感谢和拒绝可以同时存在",
        },
    ],
}


def clamp(value: int, low: int = 0, high: int = 100) -> int:
    return max(low, min(high, value))


def read_json(handler: SimpleHTTPRequestHandler) -> dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0"))
    if length <= 0:
        return {}
    raw = handler.rfile.read(length).decode("utf-8")
    return json.loads(raw)


def json_response(handler: SimpleHTTPRequestHandler, payload: dict[str, Any], status: int = 200) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def extract_json(text: str) -> dict[str, Any]:
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char != "{":
            continue
        try:
            value, _ = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    raise ValueError("AI response did not contain JSON")


def call_ai(system_prompt: str, user_prompt: str) -> dict[str, Any] | None:
    api_key = os.getenv("AI_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    base_url = os.getenv("AI_BASE_URL", "https://api.minimaxi.com/v1/chat/completions")
    model = os.getenv("AI_MODEL", "MiniMax-M2.7")
    body = {
        "model": model,
        "temperature": 0.9,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    request = urllib.request.Request(
        base_url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None

    content = result["choices"][0]["message"]["content"]
    return extract_json(content)


def local_scene(topic: str, avoid_title: str = "") -> dict[str, Any]:
    bank = SCENE_BANK.get(topic) or [item for scenes in SCENE_BANK.values() for item in scenes]
    candidates = [item for item in bank if item["title"] != avoid_title] or bank
    scene = dict(random.choice(candidates))
    scene["id"] = f"local-{random.randint(1000, 9999)}"
    scene["source"] = "local"
    return scene


def generate_scene(topic: str, avoid_title: str = "") -> dict[str, Any]:
    system_prompt = (
        "你是一个中文社交表达练习游戏的出题 AI。"
        "只返回 JSON，不要 Markdown。JSON 字段为 id, tag, title, prompt, description, skill。"
        "场景要具体、有画面感、轻量，不要像心理咨询问卷。"
        "不要重复用户刚刚练过的标题。"
    )
    user_prompt = f"围绕“{topic or '日常社交'}”生成一个新题目，避免标题“{avoid_title}”。"
    scene = call_ai(system_prompt, user_prompt)
    if scene:
        scene["source"] = "ai"
        return scene
    return local_scene(topic, avoid_title)


def make_better_answer(scene: dict[str, Any]) -> str:
    title = str(scene.get("title", ""))
    if "拒绝" in title or "求助" in title or "借" in title or "聚会" in title:
        return "不好意思，我今天状态不太够，今晚可能帮不了你。你可以先把最急的部分发我，我明天帮你看一眼思路。"
    if "老师" in title or "作业" in title or "提问" in title:
        return "老师，我中间这一步没有跟上，可以再讲一下为什么能这样变形吗？"
    if "群" in title or "提醒" in title or "文件" in title:
        return "大家好，我今晚 8 点后有空，要不要先把分工和截止时间简单列一下？"
    if "意见" in title or "方案" in title or "建议" in title:
        return "这个方向我觉得有亮点，但时间可能有点紧。要不要保留核心部分，把展示做轻一点？"
    return "嗨，我们好像是同一个小组的。我刚才看到你也在看选题，要不要等会儿简单对一下？"


def local_score(scene: dict[str, Any], answer: str) -> dict[str, Any]:
    text = answer.strip()
    scene_title = str(scene.get("title", ""))
    text_len = len(text)

    polite_words = ["请", "谢谢", "不好意思", "抱歉", "辛苦", "麻烦", "可以", "要不要", "可能", "我觉得"]
    clear_words = ["我", "今天", "现在", "今晚", "明天", "因为", "所以", "需要", "担心", "建议", "想问", "没跟上"]
    boundary_words = ["不能", "不太", "可能", "帮不了", "来不及", "有点累", "没办法", "不方便", "先", "换", "改"]
    alternative_words = ["可以", "要不要", "建议", "不如", "或者", "先", "明天", "下次", "帮你看", "发我"]
    empathy_words = ["理解", "知道", "辛苦", "抱歉", "不好意思", "谢谢", "亮点", "有道理"]
    harsh_words = ["随便", "不行", "烦", "别找我", "你自己", "关我什么事", "无语"]
    avoid_words = ["不回", "算了", "随便吧", "不知道", "都行", "行吧"]

    def hits(words: list[str]) -> int:
        return sum(1 for word in words if word in text)

    if not text:
        return {
            "source": "local",
            "total": 0,
            "level": "还没开口",
            "scores": {"clarity": 0, "politeness": 0, "boundary": 0, "empathy": 0},
            "feedback": "这次还没有输入回复。先写一句很短的话也可以，练习从开口开始。",
            "betterAnswer": make_better_answer(scene),
            "stress": 8,
            "overthink": 18,
            "courage": -4,
        }

    length_bonus = 0
    if text_len >= 8:
        length_bonus += 8
    if text_len >= 18:
        length_bonus += 10
    if text_len >= 36:
        length_bonus += 6
    if text_len > 120:
        length_bonus -= 8

    clarity = 28 + length_bonus + hits(clear_words) * 6 + hits(alternative_words) * 4
    politeness = 38 + hits(polite_words) * 8 + hits(empathy_words) * 4
    boundary = 34 + hits(boundary_words) * 9 + hits(alternative_words) * 5
    empathy = 34 + hits(empathy_words) * 10 + hits(polite_words) * 3

    if any(mark in text for mark in ["？", "?"]):
        clarity += 8
    if "老师" in scene_title or "提问" in scene_title:
        boundary += 8
        clarity += 8 if any(word in text for word in ["哪里", "为什么", "怎么", "哪一步", "这个地方"]) else 0
    if "群" in scene_title:
        boundary += 6
        clarity += 8 if any(word in text for word in ["分工", "时间", "大家", "先"]) else 0
    if "意见" in scene_title or "方案" in scene_title:
        empathy += 8 if any(word in text for word in ["亮点", "有道理", "方向", "理解"]) else 0
        boundary += 8 if any(word in text for word in ["但是", "但", "可能", "风险", "担心"]) else 0

    penalty = hits(harsh_words) * 16 + hits(avoid_words) * 10
    clarity -= penalty
    politeness -= hits(harsh_words) * 18
    boundary -= hits(avoid_words) * 8
    empathy -= hits(harsh_words) * 16

    scores = {
        "clarity": clamp(clarity),
        "politeness": clamp(politeness),
        "boundary": clamp(boundary),
        "empathy": clamp(empathy),
    }
    total = round(scores["clarity"] * 0.32 + scores["politeness"] * 0.24 + scores["boundary"] * 0.28 + scores["empathy"] * 0.16)
    level = "温和但清楚" if total >= 82 else "表达很稳" if total >= 72 else "表达基本成型" if total >= 60 else "还需要更具体"

    advice = "试着补上“原因 + 可承受的替代方案”，表达会更稳。"
    if total >= 80:
        advice = "这句话已经兼顾了自己和对方，边界清楚，语气也不硬。"
    elif scores["clarity"] < 60:
        advice = "可以把你想要什么、不能做什么说得更具体一点。"
    elif scores["boundary"] < 60:
        advice = "语气不错，再加一句明确边界，会减少后续内耗。"

    return {
        "source": "local",
        "total": total,
        "level": level,
        "scores": scores,
        "feedback": f"你在“{scene.get('title', '这个场景')}”里的回复可读性不错。{advice}",
        "betterAnswer": make_better_answer(scene),
        "stress": -16 if total >= 80 else -8 if total >= 65 else 4,
        "overthink": -22 if total >= 80 else -10 if total >= 65 else 10,
        "courage": 18 if total >= 80 else 10 if total >= 65 else 3,
    }


def score_answer(scene: dict[str, Any], answer: str) -> dict[str, Any]:
    system_prompt = (
        "你是中文社交表达练习游戏的评分 AI。只返回 JSON，不要 Markdown。"
        "JSON 字段：total(0-100), level, scores, feedback, betterAnswer, stress, overthink, courage。"
        "scores 字段包含 clarity, politeness, boundary, empathy 四个 0-100 分。"
        "反馈要温和、具体、像小游戏报告，不要像诊断。"
    )
    user_prompt = json.dumps({"scene": scene, "answer": answer}, ensure_ascii=False)
    result = call_ai(system_prompt, user_prompt)
    if result:
        result["source"] = "ai"
        total = clamp(int(result.get("total", 0)))
        result["total"] = total
        result["stress"] = -16 if total >= 80 else -8 if total >= 65 else 4
        result["overthink"] = -22 if total >= 80 else -10 if total >= 65 else 10
        result["courage"] = 18 if total >= 80 else 10 if total >= 65 else 3
        return result
    return local_score(scene, answer)


class PracticeRoomHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self) -> None:
        if self.path == "/api/status":
            json_response(
                self,
                {
                    "aiEnabled": bool(os.getenv("AI_API_KEY") or os.getenv("OPENAI_API_KEY")),
                    "model": os.getenv("AI_MODEL", "local-fallback"),
                },
            )
            return
        super().do_GET()

    def do_POST(self) -> None:
        try:
            payload = read_json(self)
            if self.path == "/api/generate-scene":
                scene = generate_scene(str(payload.get("topic", "")), str(payload.get("avoidTitle", "")))
                json_response(self, {"scene": scene})
                return
            if self.path == "/api/score-answer":
                scene = payload.get("scene") or {}
                answer = str(payload.get("answer", "")).strip()
                if not answer:
                    json_response(self, {"error": "answer is required"}, HTTPStatus.BAD_REQUEST)
                    return
                json_response(self, {"result": score_answer(scene, answer)})
                return
            json_response(self, {"error": "not found"}, HTTPStatus.NOT_FOUND)
        except Exception as exc:
            json_response(self, {"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)


def run_server(port: int) -> None:
    with ThreadingHTTPServer(("127.0.0.1", port), PracticeRoomHandler) as server:
        print(f"社恐练习室已启动：http://127.0.0.1:{port}")
        print("AI_API_KEY/OPENAI_API_KEY 已配置时使用在线 AI，否则使用本地随机题库和模拟评分。")
        print("按 Ctrl+C 结束服务")
        server.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description="启动社恐练习室小游戏")
    parser.add_argument("--port", type=int, default=8000, help="本地服务端口，默认 8000")
    args = parser.parse_args()
    run_server(args.port)


if __name__ == "__main__":
    main()
