import sys
from wcferry import Wcf, WxMsg
from config import DEEPSEEK_API_KEY
from ai_handler import get_ai_reply, clear_history

# 特殊命令
RESET_KEYWORDS = {"重置", "清除", "reset", "clear"}


def on_message(msg: WxMsg):
    """收到微信消息的回调。"""
    # 忽略自己发的消息
    if msg.from_self():
        return

    # 只处理私聊文本消息（roomid 非空表示群消息）
    if msg.roomid:
        return
    if not msg.is_text():
        return

    content = msg.content.strip()
    if not content:
        return

    sender = msg.sender

    # 处理重置命令
    if content.lower() in RESET_KEYWORDS:
        clear_history(sender)
        wcf.send_text("对话已重置。", sender)
        return

    # AI 回复
    reply = get_ai_reply(sender, content)
    wcf.send_text(reply, sender)


def main():
    if not DEEPSEEK_API_KEY or DEEPSEEK_API_KEY == "your-api-key-here":
        print("请先在 .env 文件中设置 DEEPSEEK_API_KEY")
        sys.exit(1)

    print("正在初始化 WeChatFerry...")
    try:
        global wcf
        wcf = Wcf()
    except Exception as e:
        print(f"初始化失败: {e}")
        print("请确认：1) 微信已登录  2) wechatferry 版本与微信版本匹配")
        sys.exit(1)

    print("连接微信成功，正在启动消息监听...")
    wcf.enable_recv_msg(on_message)
    print("Bot 已启动，等待消息中... (Ctrl+C 退出)")

    try:
        wcf.keep_running()
    except KeyboardInterrupt:
        print("\nBot 已停止。")


if __name__ == "__main__":
    main()
