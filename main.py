import asyncio
import logging
import os
from aiohttp import web

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer

import config
import database as db
from handlers import start, characters, battle, dice

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)

# Веб-сервер для прохождения Health-Check на бесплатных хостингах (Render Web Service)
async def handle_health_check(request):
    return web.Response(text="⚔️ RPG Fight Bot is active and running!")

async def start_health_server():
    port = int(os.getenv("PORT", 8080))
    app = web.Application()
    app.router.add_get("/", handle_health_check)
    app.router.add_get("/health", handle_handle_health_check)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    logging.info(f"🌐 Health-Check сервер запущен на порту {port}")

async def handle_handle_health_check(request):
    return web.Response(text="OK")

async def main():
    if not config.BOT_TOKEN or config.BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        logging.error("❌ ОШИБКА: Не указан BOT_TOKEN!")
        return

    await db.init_db()

    # Запуск веб-сервера для бесплатного тарифа Render Web Service
    try:
        await start_health_server()
    except Exception as e:
        logging.warning(f"Не удалось запустить health-check сервер: {e}")

    session = None
    if config.PROXY_URL:
        logging.info(f"🌐 Использование прокси для Telegram API: {config.PROXY_URL}")
        session = AiohttpSession(proxy=config.PROXY_URL)

    bot_kwargs = {"token": config.BOT_TOKEN}
    if session:
        bot_kwargs["session"] = session

    if config.TELEGRAM_API_SERVER and config.TELEGRAM_API_SERVER != "https://api.telegram.org":
        api_server = TelegramAPIServer.from_base(config.TELEGRAM_API_SERVER)
        if session:
            session.api = api_server
        else:
            bot_kwargs["session"] = AiohttpSession(api=api_server)

    bot = Bot(**bot_kwargs)
    dp = Dispatcher()

    dp.include_router(start.router)
    dp.include_router(characters.router)
    dp.include_router(battle.router)
    dp.include_router(dice.router)

    try:
        logging.info("🚀 Бот запускается...")
        me = await bot.get_me()
        logging.info(f"✅ Подключено к Telegram! Бот: @{me.username}")
        await dp.start_polling(bot)
    except Exception as e:
        logging.error(f"❌ Ошибка подключения: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("🛑 Бот остановлен.")
