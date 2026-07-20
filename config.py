import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные окружения из .env
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
# Прокси для работы из РФ: например "socks5://127.0.0.1:9050" или "http://user:pass@ip:port"
PROXY_URL: str = os.getenv("PROXY_URL", "").strip()

# Кастомный адрес Telegram API (если используется реверс-прокси или зеркало)
TELEGRAM_API_SERVER: str = os.getenv("TELEGRAM_API_SERVER", "https://api.telegram.org").strip()

# Путь к БД
DB_PATH: str = os.getenv("DB_PATH", "fight_bot.db")
