import signal
import sys
from telebot import custom_filters
from telebot.states.sync import StateMiddleware
from loader import bot
import handlers.default_handlers  # noqa
import handlers.custom_handlers  # noqa
from utils.set_bot_commands import set_default_commands


def signal_handler(_signum, _frame):
    """Обработчик сигналов для graceful shutdown"""
    print("\nBot is shutting down gracefully...")
    sys.exit(0)


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    set_default_commands(bot)
    bot.add_custom_filter(custom_filters.StateFilter(bot))
    bot.add_custom_filter(custom_filters.IsDigitFilter())
    bot.add_custom_filter(custom_filters.TextMatchFilter())
    bot.setup_middleware(StateMiddleware(bot))

    try:
        bot.infinity_polling()
    except Exception as e:
        print(f"Bot crashed with error: {e}")
