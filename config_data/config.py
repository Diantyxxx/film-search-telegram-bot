import os
from dotenv import load_dotenv, find_dotenv

if not find_dotenv():
    exit("Переменные окружения не загружены т.к отсутствует файл .env")
else:
    load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
API_KEY = os.getenv("API_KEY")
DEFAULT_COMMANDS = (
    ("start", "Запустить бота и получить приветствие"),
    ("help", "Показать список всех команд"),
    ("search", "Найти фильмы и сериалы (4 способа поиска)"),
    ("history", "Показать историю поиска фильмов"),
)
API_BASE_URL = "https://api.kinopoisk.dev/v1.4"
DB_PATH = "database.db"
