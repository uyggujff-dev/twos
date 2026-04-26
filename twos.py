"""
Telegram Bot — отправка Premium эмодзи
=======================================
Установка:  pip install python-telegram-bot
Запуск:     python premium_emoji_bot.py
"""

import asyncio
from telegram import Bot, Update, MessageEntity
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)

# ─── Настройки ────────────────────────────────────────────────
BOT_TOKEN = "8615806560:AAHmgGE5MCRsu5HvWmAXcoi-1myYYAUGmu4"  # Получите у @BotFather

# Список premium (custom) эмодзи по их ID.
# Найти ID можно, переслав стикер/эмодзи боту @RawDataBot
PREMIUM_EMOJI_IDS = [
    "5435950715669325378",  # 👍 Premium Like
    "5224257782013769471",  # 🔥 Premium Fire
    "5274099962655816924",  # 🎉 Premium Party
]


# ─── Хэндлеры ────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Приветствие при /start."""
    await update.message.reply_text(
        "Привет! Используй команды:\n"
        "/premium — отправить сообщение с premium эмодзи\n"
        "/emoji <id> — отправить конкретный custom emoji по ID\n"
        "/sticker <id> — отправить custom emoji как стикер"
    )


async def send_premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    /premium — отправляет текст с встроенными custom emoji.
    Бот подставляет placeholder-символ и задаёт entity типа custom_emoji.
    """
    # Placeholder-символ для custom emoji (любой одиночный Unicode-символ)
    placeholder = "\U0001F44D"  # 👍

    text = ""
    entities = []

    for i, emoji_id in enumerate(PREMIUM_EMOJI_IDS):
        offset = len(text.encode("utf-16-le")) // 2  # Telegram считает в UTF-16
        entities.append(
            MessageEntity(
                type=MessageEntity.CUSTOM_EMOJI,
                offset=offset,
                length=2,  # суррогатная пара = 2 UTF-16 единицы
                custom_emoji_id=emoji_id,
            )
        )
        text += placeholder
        if i < len(PREMIUM_EMOJI_IDS) - 1:
            text += " "

    await update.message.reply_text(text=text, entities=entities)


async def send_single_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    /emoji <custom_emoji_id> — отправляет одиночный custom emoji.
    Пример: /emoji 5368324170671202286
    """
    if not context.args:
        await update.message.reply_text("Использование: /emoji <custom_emoji_id>")
        return

    emoji_id = context.args[0]
    placeholder = "\U0001F47E"  # 👾

    entity = MessageEntity(
        type=MessageEntity.CUSTOM_EMOJI,
        offset=0,
        length=2,
        custom_emoji_id=emoji_id,
    )

    await update.message.reply_text(text=placeholder, entities=[entity])


async def send_as_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    /sticker <custom_emoji_id> — отправляет custom emoji стикером.
    Работает через sendSticker с emoji sticker file_id.
    """
    if not context.args:
        await update.message.reply_text("Использование: /sticker <custom_emoji_id>")
        return

    emoji_id = context.args[0]

    # getCustomEmojiStickers возвращает список стикеров по ID
    bot: Bot = context.bot
    try:
        stickers = await bot.get_custom_emoji_stickers(custom_emoji_ids=[emoji_id])
        if stickers:
            await update.message.reply_sticker(sticker=stickers[0].file_id)
        else:
            await update.message.reply_text("Эмодзи не найден.")
    except Exception as e:
        await update.message.reply_text(f"Ошибка: {e}")


# ─── Запуск ───────────────────────────────────────────────────
def main() -> None:
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("premium", send_premium))
    app.add_handler(CommandHandler("emoji", send_single_emoji))
    app.add_handler(CommandHandler("sticker", send_as_sticker))

    print("Бот запущен!")
    app.run_polling()


if name == "main":
    main()