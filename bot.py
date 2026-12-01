import os
import asyncio
import logging
from collections import defaultdict

from dotenv import load_dotenv
from google import genai
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

if not BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is missing. Add it to your .env file.")
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env file.")

client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
You are a helpful, friendly AI assistant inside Telegram.
Reply in the language the user uses, including Hindi and Hinglish.
Be clear, accurate, respectful, and honest about uncertainty.
Help with learning, writing, coding, and general questions.
"""

# In-memory chat history: it resets when the bot process restarts.
user_chats = {}
user_locks = defaultdict(asyncio.Lock)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Namaste! 👋 Main Gemini AI Bot hoon.\n\n"
        "Mujhse Hindi, English ya Hinglish mein baat karo.\n\n"
        "Commands:\n"
        "/start - Start bot\n"
        "/reset - Clear your chat memory\n"
        "/help - Show help"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bas mujhe text message bhejo aur main AI se jawab launga.\n\n"
        "/reset se tumhari temporary chat memory clear ho jayegi."
    )


async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    async with user_locks[user_id]:
        user_chats.pop(user_id, None)
    await update.message.reply_text("Chat memory clear kar di gayi hai. ♻️")


async def ask_gemini(user_id: int, message: str) -> str:
    async with user_locks[user_id]:
        chat = user_chats.get(user_id)
        if chat is None:
            chat = client.chats.create(
                model=GEMINI_MODEL,
                config={
                    "system_instruction": SYSTEM_PROMPT,
                    "temperature": 0.7,
                },
            )
            user_chats[user_id] = chat

        response = await asyncio.to_thread(chat.send_message, message)
        answer = getattr(response, "text", None)
        if not answer:
            return "Sorry, is baar AI se readable jawab nahi mila. Dobara try karo."
        return answer


async def chat_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    user_id = update.effective_user.id
    message = update.message.text.strip()
    if not message:
        return

    await update.effective_chat.send_action("typing")

    try:
        answer = await ask_gemini(user_id, message)
        # Telegram messages have a maximum length; split long answers safely.
        for start_index in range(0, len(answer), 4000):
            await update.message.reply_text(answer[start_index:start_index + 4000])
    except Exception:
        logger.exception("Gemini request failed")
        await update.message.reply_text(
            "⚠️ AI request mein problem aayi. API key, model name, internet "
            "connection aur Gemini API quota check karke dobara try karo."
        )


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(
        MessageHandler(
            filters.ChatType.PRIVATE & filters.TEXT & ~filters.COMMAND,
            chat_handler,
        )
    )

    logger.info("Gemini Telegram bot is starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
