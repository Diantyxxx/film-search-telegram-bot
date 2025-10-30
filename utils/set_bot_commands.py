from telebot import TeleBot
from telebot.types import BotCommand
from config_data.config import DEFAULT_COMMANDS


def set_default_commands(bot: TeleBot) -> None:
    """
    Устанавливает меню команд бота для быстрого доступа пользователя.

    Args:
        bot: Экземпляр телеграм бота
    """
    bot.set_my_commands([BotCommand(*i) for i in DEFAULT_COMMANDS])
