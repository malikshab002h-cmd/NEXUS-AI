# Gemini AI Telegram Bot

A Python Telegram bot that uses Google's Gemini API for private-chat text conversations.

## Features

- Hindi, English and Hinglish responses
- Separate temporary conversation context per Telegram user
- `/start`, `/help` and `/reset` commands
- Long replies are split to fit Telegram message limits
- API keys are loaded from environment variables

## 1. Create API credentials

1. Create a Telegram bot with [@BotFather](https://t.me/BotFather) and copy its token.
2. Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey).

Keep both keys private. Never commit `.env` to GitHub.

## 2. Termux setup

```bash
pkg update -y && pkg upgrade -y
pkg install python git unzip -y
```

Unzip the project, enter its folder, then run:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env
python bot.py
```

Put your real Telegram token and Gemini API key in `.env` before starting.

## 3. GitHub setup

Create a new empty GitHub repository. In the project folder:

```bash
git init
git add .
git commit -m "Initial Gemini Telegram bot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your own repository URL.

The `.gitignore` file excludes `.env`. Check before pushing that no secret key appears in tracked files.

## 4. Run it again later

```bash
cd gemini_telegram_bot
source venv/bin/activate
python bot.py
```

## Notes

- The bot uses long polling. Keep the process running for the bot to stay online.
- Chat memory is stored in RAM and resets when the process restarts.
- Gemini API availability, quotas and pricing depend on your Google account and current API plan.
- Default model: `gemini-2.5-flash`. You can change `GEMINI_MODEL` in `.env` to a model available to your API key.
