from telebot.types import Message
from config_data.config import DEFAULT_COMMANDS
from loader import bot
from states.states import MyStates


@bot.message_handler(commands=["start"])
def start(message: Message) -> None:
    """
    Обработчик команды /start.
    Приветствует пользователя, описывает возможности бота и устанавливает базовое состояние.
    """
    bot.reply_to(
        message,
        f"🎬 Привет, {message.from_user.first_name}!\n\n"
        "Я - твой персональный гид по миру кино! 🎭\n\n"
        "🔍 <b>Что я умею:</b>\n"
        "• Искать фильмы и сериалы по названию\n"
        "• Подбирать кино по рейтингу Кинопоиска\n"
        "• Находить низкобюджетные шедевры\n"
        "• Показывать высокобюджетные блокбастеры\n"
        "• 📖 <b>Сохранять историю всех твоих поисков</b>\n"
        "• ✅ Отмечать просмотренные фильмы\n"
        "• 🔄 Возвращаться к старым находкам\n\n"
        "💡 <i>Все найденные фильмы автоматически сохраняются в историю, "
        "чтобы ты мог вернуться к ним позже!</i>\n\n"
        "Чтобы начать поиск, напиши <b>/search</b>\n"
        "Чтобы посмотреть историю, напиши <b>/history</b>",
        parse_mode="HTML",
    )
    bot.set_state(message.from_user.id, MyStates.base, message.chat.id)


@bot.message_handler(commands=["help"])
def bot_help(message: Message) -> None:
    """
    Обработчик команды /help.
    Показывает пользователю список всех доступных команд с их описаниями.
    """
    text = [f"/{command} - {desk}" for command, desk in DEFAULT_COMMANDS]
    bot.reply_to(
        message,
        "🆘 <b>Доступные команды:</b>\n\n" + "\n".join(text),
        parse_mode="HTML",
    )


@bot.message_handler(state=MyStates.base)
def bot_echo(message: Message) -> None:
    """
    Эхо-хендлер для сообщений в базовом состоянии.
    """
    # Игнорируем команды - их обрабатывают другие хендлеры
    if message.text.startswith("/"):
        return

    bot.reply_to(
        message,
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        "Рад тебя видеть! Я - бот для поиска фильмов и сериалов. 🎬\n\n"
        "Ты написал: " + message.text + "\n\n"
        "Но я лучше всего умею искать кино! 🍿\n\n"
        "🎯 <b>Мои возможности:</b>\n"
        "• /search - Найти фильмы (4 способа поиска)\n"
        "• /history - Посмотреть историю поисков\n"
        "• /help - Все команды\n\n"
        "💡 <i>Все найденные фильмы сохраняются в историю, "
        "чтобы ты мог вернуться к ним в любой момент!</i>",
        parse_mode="HTML",
    )
    bot.set_state(message.from_user.id, MyStates.base, message.chat.id)
