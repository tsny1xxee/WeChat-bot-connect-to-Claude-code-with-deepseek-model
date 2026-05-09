import openai
from config import DEEPSEEK_API_KEY, DEEPSEEK_MODEL, MAX_HISTORY, SYSTEM_PROMPT

client = openai.OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")

# 按 sender wxid 维护独立对话历史
conversations: dict[str, list[dict]] = {}


def get_ai_reply(sender: str, content: str) -> str:
    """对指定 sender 的消息生成 AI 回复。"""
    history = conversations.setdefault(sender, [])
    history.append({"role": "user", "content": content})

    # 截断超出限制的历史
    if len(history) > MAX_HISTORY * 2:
        history[:] = history[-(MAX_HISTORY * 2):]

    try:
        response = client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            max_tokens=2048,
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + history,
        )
        reply = response.choices[0].message.content
        history.append({"role": "assistant", "content": reply})
        return reply

    except openai.RateLimitError:
        history.pop()
        return "请求太频繁了，请稍后再试。"

    except openai.APIError as e:
        history.pop()
        print(f"[API Error] {e}")
        return "AI 服务暂时不可用，请稍后再试。"

    except Exception as e:
        history.pop()
        print(f"[Unexpected Error] {e}")
        return "出了点问题，请稍后再试。"


def clear_history(sender: str):
    """清除指定 sender 的对话历史。"""
    conversations.pop(sender, None)
