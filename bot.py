import os
import time
import urllib.request
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

# 최신 봇 토큰 입력 (필요시 Render Environment Variables의 BOT_TOKEN 사용 가능)
BOT_TOKEN = os.environ.get("9032744181:AAE-_7CgeYCc0GoIvXMROdp4qKJ3PlLC7JU").strip()

# 초신성 트레이딩룸 채널 ID / 초신성 트룸대화방 그룹 ID
SOURCE_ID = -1004431649167
TARGET_ID = -5406590761

# Render 외부 URL (환경변수가 비어있으면 기본 웹 서비스 주소로 호출)
RENDER_URL = (
    os.environ.get("RENDER_EXTERNAL_URL")
    or "https://telegram-bot-1-wq38.onrender.com"
).strip()


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        pass


def start_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


def keep_alive_loop():
    if not RENDER_URL:
        return
    while True:
        time.sleep(600)  # 10분(600초)마다 주기적으로 서비스 주소 호출
        try:
            with urllib.request.urlopen(RENDER_URL, timeout=10) as resp:
                resp.read()
        except Exception:
            pass


async def forward_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.channel_post or update.edited_channel_post
    if msg and msg.chat.id == SOURCE_ID:
        await context.bot.forward_message(
            chat_id=TARGET_ID,
            from_chat_id=SOURCE_ID,
            message_id=msg.message_id,
        )


if __name__ == "__main__":
    threading.Thread(target=start_health_server, daemon=True).start()
    threading.Thread(target=keep_alive_loop, daemon=True).start()

    while True:
        try:
            app = ApplicationBuilder().token(BOT_TOKEN).build()
            app.add_handler(MessageHandler(filters.Chat(SOURCE_ID), forward_post))
            print("🚀 주기적 깨우기 포함 24시간 봇 작동 시작!")
            app.run_polling(drop_pending_updates=True)
        except Exception as e:
            print(f"봇 루프 오류, 5초 뒤 재시도: {e}")
            time.sleep(5)
