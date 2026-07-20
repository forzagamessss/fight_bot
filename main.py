import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer

import config
import database as db
from handlers import start, characters, battle, dice

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)

async def main():
    if not config.BOT_TOKEN or config.BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        logging.error("❌ ОШИБКА: Не указан BOT_TOKEN! Пожалуйста, добавьте токен вашего бота в файл .env")
        print("\n=======================================================")
        print("❌ ОШИБКА: BOT_TOKEN не заполнен в файле .env")
        print("Получите токен у @BotFather в Telegram и вставьте в .env")
        print("=======================================================\n")
        return

    # Инициализация базы данных
    await db.init_db()

    # Настройка сессии и прокси (для обхода блокировок в РФ)
    session = None
    if config.PROXY_URL:
        logging.info(f"🌐 Использование прокси для Telegram API: {config.PROXY_URL}")
        session = AiohttpSession(proxy=config.PROXY_URL)

    # Кастомный API сервер (если используется зеркало/реверс-прокси)
    bot_kwargs = {"token": config.BOT_TOKEN}
    if session:
        bot_kwargs["session"] = session

    if config.TELEGRAM_API_SERVER and config.TELEGRAM_API_SERVER != "https://api.telegram.org":
        logging.info(f"🔗 Использование альтернативного Telegram API сервера: {config.TELEGRAM_API_SERVER}")
        api_server = TelegramAPIServer.from_base(config.TELEGRAM_API_SERVER)
        if session:
            session.api = api_server
        else:
            bot_kwargs["session"] = AiohttpSession(api=api_server)

    bot = Bot(**bot_kwargs)
    dp = Dispatcher()

    # Регистрация роутеров
    dp.include_router(start.router)
    dp.include_router(characters.router)
    dp.include_router(battle.router)
    dp.include_router(dice.router)

    try:
        logging.info("🚀 Бот запускается...")
        # Проверка подключения
        me = await bot.get_me()
        logging.info(f"✅ Успешное подключение! Имя бота: @{me.username}")
        await dp.start_polling(bot)
    except Exception as e:
        logging.error(f"❌ Ошибка при запуске бота: {e}")
        if "Cannot connect" in str(e) or "Timeout" in str(e) or "ClientConnectorError" in str(e):
            print("\n=======================================================")
            print("❌ НЕ УДАЛОСЬ ПОДКЛЮЧИТЬСЯ К TELEGRAM API!")
            print("Возможные причины:")
            print("1. Заблокирован доступ к api.telegram.org у вашего провайдера.")
            print("   -> Решение: Включите VPN на ПК или укажите PROXY_URL в файле .env")
            print("   -> Пример для .env: PROXY_URL=socks5://127.0.0.1:9050")
            print("2. Указан неверный BOT_TOKEN.")
            print("=======================================================\n")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("🛑 Бот остановлен.")
