from telebot.types import Message, CallbackQuery
from database.services.history_services import history_service
from loader import bot
from states.states import MyStates
from api.api import search_by_name, search_by_rating, search_by_budget
from keyboards.inline.custom_keyboards import (
    gen_markup,
    create_genres_keyboard,
    create_count_keyboard,
    create_navigation_keyboard,
)
from utils.formatters import create_film_caption


@bot.message_handler(commands=["search"])
def method(message: Message) -> None:
    """
    Обработчик команды /search.
    Инициирует процесс поиска, сбрасывая предыдущее состояние и предлагая выбрать метод поиска.
    """
    # Сбрасываем состояние и очищаем данные
    bot.delete_state(message.from_user.id, message.chat.id)

    bot.send_message(
        message.from_user.id,
        "Пожалуйста, выберите, каким способом вы хотите найти фильм или сериал.",
        reply_markup=gen_markup(),
    )


@bot.callback_query_handler(func=lambda call: call.data == "name")
def set_name(call: CallbackQuery) -> None:
    """
    Обработчик выбора поиска по названию.
    Устанавливает состояние ожидания ввода названия и сохраняет тип поиска.
    """
    bot.edit_message_reply_markup(call.from_user.id, call.message.message_id)

    # Устанавливаем состояние и сохраняем данные
    bot.set_state(call.from_user.id, MyStates.waiting_for_query, call.message.chat.id)
    with bot.retrieve_data(call.from_user.id, call.message.chat.id) as data:
        data["search_type"] = "name"

    bot.send_message(call.from_user.id, "Введите название фильма или сериала")


@bot.callback_query_handler(func=lambda call: call.data == "rating")
def set_rating(call: CallbackQuery) -> None:
    """
    Обработчик выбора поиска по рейтингу.
    Устанавливает состояние ожидания ввода рейтинга и сохраняет тип поиска.
    """
    bot.edit_message_reply_markup(call.from_user.id, call.message.message_id)
    bot.set_state(call.from_user.id, MyStates.waiting_for_query, call.message.chat.id)

    with bot.retrieve_data(call.from_user.id, call.message.chat.id) as data:
        data["search_type"] = "rating"

    bot.send_message(
        call.from_user.id,
        "Введите рейтинг или диапазон рейтинга (например, 7.5 или 8-10)",
    )


@bot.callback_query_handler(func=lambda call: call.data == "low_budget")
def set_low_budget(call: CallbackQuery) -> None:
    """
    Обработчик выбора поиска низкобюджетных фильмов.
    Устанавливает состояние выбора жанра и сохраняет тип поиска.
    """
    bot.edit_message_reply_markup(call.from_user.id, call.message.message_id)
    bot.set_state(call.from_user.id, MyStates.waiting_for_genre, call.message.chat.id)

    with bot.retrieve_data(call.from_user.id, call.message.chat.id) as data:
        data["search_type"] = "low_budget"

    ask_for_genre(call.from_user.id)


@bot.callback_query_handler(func=lambda call: call.data == "high_budget")
def set_high_budget(call: CallbackQuery) -> None:
    """
    Обработчик выбора поиска высокобюджетных фильмов.
    Устанавливает состояние выбора жанра и сохраняет тип поиска.
    """
    bot.edit_message_reply_markup(call.from_user.id, call.message.message_id)
    bot.set_state(call.from_user.id, MyStates.waiting_for_genre, call.message.chat.id)

    with bot.retrieve_data(call.from_user.id, call.message.chat.id) as data:
        data["search_type"] = "high_budget"

    ask_for_genre(call.from_user.id)


def ask_for_genre(user_id: int) -> None:
    """
    Запрашивает у пользователя выбор жанра фильма.
    Отображает клавиатуру с доступными жанрами для выбора.
    """
    bot.send_message(
        user_id, "🎭 Выберите жанр:", reply_markup=create_genres_keyboard()
    )


@bot.callback_query_handler(
    func=lambda call: call.data.startswith("genre_"), state=MyStates.waiting_for_genre
)
def handle_genre_selection(call: CallbackQuery) -> None:
    """
    Обрабатывает выбор жанра пользователем.
    Сохраняет выбранный жанр и переходит к запросу количества результатов.
    """
    user_id = call.from_user.id
    chat_id = call.message.chat.id
    genre = call.data.replace("genre_", "")

    with bot.retrieve_data(user_id, chat_id) as data:
        data["genre"] = genre

    bot.edit_message_reply_markup(user_id, call.message.message_id)

    # Переходим в следующее состояние
    bot.set_state(user_id, MyStates.waiting_for_count, chat_id)
    ask_for_count(user_id)


def ask_for_count(user_id: int) -> None:
    """
    Запрашивает у пользователя количество отображаемых результатов.
    Отображает клавиатуру с вариантами количества фильмов.
    """
    bot.send_message(
        user_id, "🔢 Сколько фильмов показать?", reply_markup=create_count_keyboard()
    )


@bot.callback_query_handler(
    func=lambda call: call.data.startswith("count_"), state=MyStates.waiting_for_count
)
def handle_count_selection(call: CallbackQuery) -> None:
    """
    Обрабатывает выбор количества результатов.
    Сохраняет выбранное количество и запускает процесс поиска.
    """
    user_id = call.from_user.id
    chat_id = call.message.chat.id
    count = int(call.data.replace("count_", ""))

    with bot.retrieve_data(user_id, chat_id) as data:
        data["limit"] = count
        data["username"] = call.from_user.username or "user"
        data["first_name"] = call.from_user.first_name or "User"

    bot.edit_message_reply_markup(user_id, call.message.message_id)

    # Переходим в состояние показа результатов
    bot.set_state(user_id, MyStates.showing_results, chat_id)
    perform_search(user_id, chat_id)


@bot.message_handler(state=MyStates.waiting_for_query)
def handle_query_input(message: Message) -> None:
    """
    Обрабатывает ввод пользователем названия фильма или рейтинга.
    Сохраняет введенные данные и переходит к следующему шагу в зависимости от типа поиска.
    """
    user_id = message.from_user.id
    chat_id = message.chat.id

    with bot.retrieve_data(user_id, chat_id) as data:
        data["query"] = message.text
        search_type = data["search_type"]

    # Переходим в следующее состояние в зависимости от типа поиска
    if search_type == "name":
        bot.set_state(user_id, MyStates.waiting_for_count, chat_id)
        ask_for_count(user_id)
    elif search_type == "rating":
        bot.set_state(user_id, MyStates.waiting_for_genre, chat_id)
        ask_for_genre(user_id)


def perform_search(user_id: int, chat_id: int) -> None:
    """
    Выполняет поиск фильмов на основе собранных параметров.
    Обращается к API, обрабатывает результаты, сохраняет в историю
    и отображает первый найденный фильм.
    """
    try:
        with bot.retrieve_data(user_id, chat_id) as data:
            search_type = data["search_type"]
            limit = data.get("limit", 10)
            genre = data.get("genre")
            query = data.get("query")
            username = data.get("username", "User")
            first_name = data.get("first_name", "User")

        results = None
        # Выполняем поиск
        if search_type == "name":
            results = search_by_name(query=query, limit=limit)
        elif search_type == "rating":
            results = search_by_rating(rating=query, genre=genre, limit=limit)
        elif search_type == "low_budget":
            results = search_by_budget(budget_type="low", genre=genre, limit=limit)
        elif search_type == "high_budget":
            results = search_by_budget(budget_type="high", genre=genre, limit=limit)

        if not results:
            bot.send_message(user_id, "❌ По вашему запросу ничего не найдено")
            return

        # ФИЛЬТРУЕМ и НОРМАЛИЗУЕМ названия
        valid_results = []

        for film in results:
            film_name = film.get("name")

            # Создаем копию для безопасности
            film_copy = film.copy()

            # Исправляем проблемные названия
            if not film_name or film_name.strip() == "" or film_name == "None":
                film_copy["name"] = "Без названия"
                # Добавляем год для лучшей идентификации
                year = film.get("year")
                if year:
                    film_copy["name"] = f"Без названия ({year})"

            valid_results.append(film_copy)

        if not valid_results:
            bot.send_message(user_id, "❌ По вашему запросу ничего не найдено")
            return

        # Обеспечиваем search_query для поиска по бюджету (где query может быть None)
        effective_query = query
        if not effective_query:
            if search_type == "low_budget":
                effective_query = "низкобюджетные фильмы"
            elif search_type == "high_budget":
                effective_query = "высокобюджетные фильмы"
            else:
                effective_query = f"поиск по {search_type}"

        # Сохраняем ТОЛЬКО ВАЛИДНЫЕ результаты в базу данных
        for film in valid_results:
            history_service.save_search_to_history(
                user_id=user_id,
                username=username,
                first_name=first_name,
                film_data=film,
                search_query=effective_query,  # Используем гарантированно не-NULL query
                search_type=search_type,
            )

        # Сохраняем ВАЛИДНЫЕ результаты в состояние
        with bot.retrieve_data(user_id, chat_id) as data:
            data["films"] = valid_results
            data["current_page"] = 0

        # Показываем первый результат
        show_film_page(user_id, chat_id, 0)

    except ValueError:
        bot.send_message(user_id, "❌ Пожалуйста, введите корректный рейтинг (число)")
    except Exception as e:
        print(f"Search error: {e}")
        bot.send_message(user_id, "❌ Произошла ошибка при поиске")


def show_film_page(user_id: int, chat_id: int, page_num: int) -> None:
    """
    Отображает страницу с информацией о фильме.
    Показывает постер, описание и навигацию по результатам поиска.
    """
    with bot.retrieve_data(user_id, chat_id) as data:
        films = data["films"]
        search_type = data["search_type"]

        if page_num < 0 or page_num >= len(films):
            return

        film = films[page_num]
        data["current_page"] = page_num

        # Формируем caption
        caption = create_film_caption(film, page_num, len(films))

        # Создаем клавиатуру навигации
        keyboard = create_navigation_keyboard(page_num, len(films), search_type)

    # Удаляем предыдущее сообщение (если есть)
    try:
        if "last_message_id" in data:
            bot.delete_message(user_id, data["last_message_id"])
    except Exception as e:
        # Игнорируем ошибки "message not found", логируем остальные
        if "message to delete not found" not in str(e).lower():
            print(f"Ошибка при удалении сообщения: {e}")

    # Отправляем сообщение
    try:
        poster_url = film.get("poster", {}).get("url")
        if poster_url:
            msg = bot.send_photo(
                chat_id=user_id,
                photo=poster_url,
                caption=caption,
                reply_markup=keyboard,
                parse_mode="HTML",
            )
        else:
            msg = bot.send_message(
                user_id, caption, reply_markup=keyboard, parse_mode="HTML"
            )

        # Сохраняем ID сообщения
        with bot.retrieve_data(user_id, chat_id) as data:
            data["last_message_id"] = msg.message_id

    except Exception as e:
        print(f"ERROR in show_film_page: {e}")
        bot.send_message(user_id, caption, reply_markup=keyboard, parse_mode="HTML")
