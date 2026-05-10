"""Starter bot template (bot.py)

This file provides a minimal, multi-mode Python bot template you can adapt.
Modes supported (choose via BOT_MODE env var or --mode CLI arg):
  - cli: simple interactive command-line echo bot
  - telegram: a basic polling Telegram bot using python-telegram-bot (v13+)
  - discord: a simple Discord bot using discord.py
  - webhook: Flask app to receive Telegram webhooks

Set the BOT_TOKEN environment variable to your bot token.

Notes:
  - Optional dependencies: python-telegram-bot, discord.py, Flask
  - The file uses safe optional imports; if a library is unavailable the
    corresponding mode will raise a clear error.

Usage examples:
  BOT_MODE=cli python bot.py
  BOT_MODE=telegram BOT_TOKEN=... python bot.py
  BOT_MODE=discord BOT_TOKEN=... python bot.py
  BOT_MODE=webhook BOT_TOKEN=... python bot.py

"""

import os
import logging
import argparse
import sys

# Optional third-party libraries are imported only if available.
try:
    from telegram import Update, Bot
    from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
    TELEGRAM_AVAILABLE = True
except Exception:
    TELEGRAM_AVAILABLE = False

try:
    import discord
    from discord.ext import commands
    DISCORD_AVAILABLE = True
except Exception:
    DISCORD_AVAILABLE = False

try:
    from flask import Flask, request
    FLASK_AVAILABLE = True
except Exception:
    FLASK_AVAILABLE = False

# Configuration variables (can be overridden by environment variables)
BOT_MODE = os.getenv("BOT_MODE", None)  # 'cli', 'telegram', 'discord', 'webhook'
BOT_TOKEN = os.getenv("BOT_TOKEN", None)
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "5000"))

# Helper: logger
def create_logger():
    logger = logging.getLogger("starter-bot")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        handler.setFormatter(fmt)
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger

logger = create_logger()

# CLI mode: simple interactive bot
def run_cli_bot():
    """Run a basic interactive CLI bot that echoes input."""
    logger.info("Starting CLI bot. Type 'quit' or Ctrl+C to exit.")
    try:
        while True:
            text = input("> ")
            if text.strip().lower() in ("quit", "exit"):
                logger.info("Goodbye.")
                break
            print(f"You said: {text}")
    except KeyboardInterrupt:
        logger.info("Interrupted. Exiting.")

# Telegram mode: polling bot
def start_command(update: 'Update', context: 'CallbackContext'):
    update.message.reply_text("Hello! This is a starter Telegram bot.")

def echo_message(update: 'Update', context: 'CallbackContext'):
    text = update.message.text or ""
    update.message.reply_text(f"Echo: {text}")

def run_telegram_bot(token: str):
    if not TELEGRAM_AVAILABLE:
        raise RuntimeError("python-telegram-bot is not installed. Install it with `pip install python-telegram-bot`.")
    updater = Updater(token=token, use_context=True)
    dp = updater.dispatcher
    dp.add_handler(CommandHandler("start", start_command))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, echo_message))
    logger.info("Starting Telegram polling bot...")
    updater.start_polling()
    updater.idle()

# Discord mode: simple bot that responds to !ping
def run_discord_bot(token: str):
    if not DISCORD_AVAILABLE:
        raise RuntimeError("discord.py is not installed. Install it with `pip install discord.py`.")

    bot = commands.Bot(command_prefix="!")

    @bot.event
    async def on_ready():
        logger.info(f"Logged in as {bot.user} (id={bot.user.id})")

    @bot.command(name="ping")
    async def ping(ctx):
        await ctx.send("Pong!")

    logger.info("Starting Discord bot...")
    bot.run(token)

# Webhook mode: Flask app for Telegram webhooks
def create_webhook_app(token: str):
    if not FLASK_AVAILABLE:
        raise RuntimeError("Flask is not installed. Install it with `pip install Flask`.")
    if not TELEGRAM_AVAILABLE:
        raise RuntimeError("python-telegram-bot is not installed. Install it with `pip install python-telegram-bot`.")

    app = Flask(__name__)
    bot = Bot(token=token)

    @app.route("/healthz", methods=["GET"])
    def health():
        return "OK", 200

    @app.route(f"/webhook/{token}", methods=["POST"])
    def telegram_webhook():
        data = request.get_json(force=True)
        # Minimal handling: reply to text messages
        try:
            if "message" in data and "text" in data["message"]:
                chat_id = data["message"]["chat"]["id"]
                text = data["message"]["text"]
                bot.send_message(chat_id=chat_id, text=f"Echo (webhook): {text}")
        except Exception as e:
            logger.exception("Error handling webhook" )
        return "", 200

    return app

def run_webhook(token: str, host: str = HOST, port: int = PORT):
    app = create_webhook_app(token)
    logger.info(f"Starting Flask webhook on {host}:{port}")
    app.run(host=host, port=port)

# Entry point
def main():
    parser = argparse.ArgumentParser(description="Starter bot supporting multiple modes.")
    parser.add_argument("--mode", help="bot mode (cli, telegram, discord, webhook)")
    args = parser.parse_args()

    mode = args.mode or BOT_MODE or "cli"
    token = BOT_TOKEN

    logger.info(f"Selected mode: {mode}")

    if mode == "cli":
        run_cli_bot()
    elif mode == "telegram":
        if not token:
            logger.error("BOT_TOKEN is required for telegram mode")
            sys.exit(1)
        run_telegram_bot(token)
    elif mode == "discord":
        if not token:
            logger.error("BOT_TOKEN is required for discord mode")
            sys.exit(1)
        run_discord_bot(token)
    elif mode == "webhook":
        if not token:
            logger.error("BOT_TOKEN is required for webhook mode")
            sys.exit(1)
        run_webhook(token)
    else:
        logger.error(f"Unknown mode: {mode}")
        sys.exit(1)

if __name__ == "__main__":
    main()
