from telebot import TeleBot
from telebot.storage import StateMemoryStorage
from config_data import config

# Хранилище состояний для управления диалогами
storage = StateMemoryStorage()

# Основной экземпляр бота с настройками
bot = TeleBot(token=config.BOT_TOKEN, state_storage=storage, use_class_middlewares=True)
