"""Milo Docs Bot — Vercel serverless entrypoint.

Runs the same python-telegram-bot Application from bot.py behind a Flask
app, as a Vercel Python serverless function (api/index.py). Telegram calls
this function per update via webhook, so the bot sleeps between messages
and costs nothing on the Vercel Hobby free plan (no card).

Setup:
  1. Repo must contain bot.py, requirements.txt (python-telegram-bot + flask)
     and this file at api/index.py.
  2. Vercel project from the repo, env var BOT_TOKEN set in the dashboard.
  3. Set the Telegram webhook (once, from BotFather's token) to:
     https://<project>.vercel.app/<BOT_TOKEN>
     (use the Bot API setWebhook call; the app does NOT set it itself.)
  4. vercel.json rewrites every path to /api/index.py. Vercel delivers the
     rewritten path to Flask, so the webhook is registered on /api/index.py
     (and /index.py) as well as /<TOKEN>, and the health check on "/" too.

The Application is built lazily on the first request and cached in the
function's global scope, so warm invocations answer immediately; only a
cold start pays the import + initialize cost.
"""

import asyncio
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, request
from telegram import Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    PreCheckoutQueryHandler,
    filters,
)

import bot as milo

TOKEN = os.environ.get("BOT_TOKEN")

_application = None


def get_application():
    global _application
    if _application is None:
        if not TOKEN:
            raise RuntimeError("BOT_TOKEN env var is missing")
        _application = Application.builder().token(TOKEN).build()
        _application.add_handler(CommandHandler("start", milo.start))
        _application.add_handler(CommandHandler("help", milo.help_command))
        _application.add_handler(CommandHandler("stories", milo.stories_command))
        _application.add_handler(CommandHandler("premium", milo.premium_command))
        _application.add_handler(CommandHandler("vip", milo.vip_command))
        _application.add_handler(CommandHandler("links", milo.links_command))
        _application.add_handler(CallbackQueryHandler(milo.button_handler))
        _application.add_handler(PreCheckoutQueryHandler(milo.pre_checkout_handler))
        _application.add_handler(
            MessageHandler(filters.SUCCESSFUL_PAYMENT, milo.successful_payment_handler)
        )
        _application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, milo.unknown_message)
        )
        asyncio.run(_application.initialize())
    return _application


flask_app = Flask(__name__)


@flask_app.post(f"/{TOKEN}" if TOKEN else "/__missing_token__")
@flask_app.post("/api/index.py")
@flask_app.post("/index.py")
def telegram_webhook():
    application = get_application()
    update = Update.de_json(request.get_json(force=True), application.bot)
    asyncio.run(application.process_update(update))
    return "ok"


@flask_app.get("/")
@flask_app.get("/api/index.py")
@flask_app.get("/index.py")
def index():
    return "Milo Docs Bot is running 👻"


# Vercel's Python runtime serves the `app` variable.
app = flask_app
