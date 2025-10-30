from telebot.types import CallbackQuery
from database.services.history_services import history_service
from handlers.custom_handlers.history_handlers import (
    show_history_page,
    load_history_by_period,
)
from handlers.custom_handlers.search_handlers import show_film_page
from keyboards.inline.custom_keyboards import gen_markup, create_history_period_keyboard
from loader import bot
from states.states import MyStates


@bot.callback_query_handler(
    func=lambda call: any(
        [
            "_prev_" in call.data,
            "_next_" in call.data,
        ]
    ),
    state=MyStates.showing_results,
)
def handle_search_navigation(call: CallbackQuery) -> None:
    """
    Обрабатывает навигацию по страницам результатов поиска.
    Отвечает за переключение между фильмами при нажатии кнопок "Назад" и "Вперед".
    Извлекает тип действия и номер страницы из callback_data для определения направления навигации.

    """
    user_id = call.from_user.id
    chat_id = call.message.chat.id

    try:
        with bot.retrieve_data(user_id, chat_id) as data:
            if "films" not in data:
                bot.answer_callback_query(call.id, "❌ Сессия поиска истекла")
                return

            # Ищем _prev_ или _next_ в строке
            if "_prev_" in call.data:
                action = "prev"
                # Берем часть ПОСЛЕ _prev_ как страницу
                parts = call.data.split("_prev_")
                current_page = int(parts[1])
            elif "_next_" in call.data:
                action = "next"
                parts = call.data.split("_next_")
                current_page = int(parts[1])
            else:
                bot.answer_callback_query(call.id, "❌ Неизвестное действие")
                return

            if action == "prev":
                new_page = current_page - 1
                if new_page < 0:
                    bot.answer_callback_query(call.id, "❌ Это первая страница")
                    return
                show_film_page(user_id, chat_id, new_page)
            elif action == "next":
                new_page = current_page + 1
                if new_page >= len(data["films"]):
                    bot.answer_callback_query(call.id, "❌ Это последняя страница")
                    return
                show_film_page(user_id, chat_id, new_page)

        bot.answer_callback_query(call.id)

    except Exception as e:
        print(f"Navigation error: {e}")
        bot.answer_callback_query(call.id, "❌ Ошибка навигации")


@bot.callback_query_handler(func=lambda call: call.data == "search_new")
def new_search(call: CallbackQuery) -> None:
    """
    Обрабатывает запрос на новый поиск.
    Сбрасывает текущее состояние поиска и возвращает пользователя к выбору метода поиска.
    Очищает все данные предыдущего поиска для начала новой сессии.
    """
    # Сбрасываем состояние и начинаем заново
    bot.delete_state(call.from_user.id, call.message.chat.id)
    bot.send_message(
        call.from_user.id, "Выберите метод поиска:", reply_markup=gen_markup()
    )


@bot.callback_query_handler(
    func=lambda call: call.data in ["history_prev", "history_next"]
)
def handle_history_navigation(call: CallbackQuery) -> None:
    """
    Обрабатывает навигацию по истории поиска.
    """
    user_id = call.from_user.id
    chat_id = call.message.chat.id

    try:
        with bot.retrieve_data(user_id, chat_id) as data:
            if "history" not in data or not data["history"]:
                bot.answer_callback_query(call.id, "❌ История не найдена")
                return

            current_page = data.get("history_page", 0)
            all_history = data["history"]
            total_pages = len(all_history)

            if call.data == "history_prev":
                new_page = current_page - 1
                if new_page < 0:
                    bot.answer_callback_query(call.id, "❌ Это первая страница")
                    return

            elif call.data == "history_next":
                new_page = current_page + 1
                if new_page >= total_pages:
                    bot.answer_callback_query(call.id, "❌ Это последняя страница")
                    return

        # Вызываем show_history_page ПОСЛЕ выхода из контекста
        show_history_page(user_id, chat_id, new_page)
        bot.answer_callback_query(call.id)

    except Exception as e:
        print(f"History navigation error: {e}")
        bot.answer_callback_query(call.id, "❌ Ошибка навигации")


@bot.callback_query_handler(func=lambda call: call.data.startswith("mark_seen_"))
def handle_mark_seen(call: CallbackQuery) -> None:
    """
    Обрабатывает отметку фильма как просмотренного.
    """
    user_id = call.from_user.id
    chat_id = call.message.chat.id

    try:
        film_id = int(call.data.replace("mark_seen_", ""))

        # Сначала обновляем в базе
        success, new_status = history_service.toggle_film_seen_status(film_id)

        if not success:
            bot.answer_callback_query(call.id, "❌ Ошибка при обновлении статуса")
            return

        # Получаем текущий период из состояния
        with bot.retrieve_data(user_id, chat_id) as data:
            current_period = data.get("history_period")
            current_start_date = data.get("history_start_date")
            current_end_date = data.get("history_end_date")

        # Перезагружаем историю с учетом текущего периода
        if current_start_date and current_end_date:
            # Если есть конкретные даты - загружаем за тот же период
            all_history_records = history_service.get_user_search_history_by_date(
                user_id, current_start_date, current_end_date, limit=100
            )
        else:
            # Иначе загружаем всю историю
            all_history_records = history_service.get_user_search_history(
                user_id, limit=100
            )

        history_data = []
        for film in all_history_records:
            film_dict = {
                "film_id": film.film_id,
                "name": film.name,
                "description": film.description,
                "rating": film.rating,
                "year": film.year,
                "genres": film.genres,
                "age_rating": film.age_rating,
                "poster_url": film.poster_url,
                "search_query": film.search_query,
                "search_type": film.search_type,
                "is_seen": film.is_seen,
                "date": film.date.isoformat() if film.date else None,
            }
            history_data.append(film_dict)

        # Обновляем состояние
        with bot.retrieve_data(user_id, chat_id) as data:
            # Находим текущую страницу по film_id
            current_page = 0
            for i, film_data in enumerate(history_data):
                if film_data["film_id"] == film_id:
                    current_page = i
                    break

            data["history"] = history_data
            data["history_page"] = current_page
            # Сохраняем период (если он был)
            if current_period:
                data["history_period"] = current_period
            if current_start_date and current_end_date:
                data["history_start_date"] = current_start_date
                data["history_end_date"] = current_end_date

            status_text = "просмотренный ✅" if new_status else "непросмотренный 👀"
            bot.answer_callback_query(call.id, f"Фильм отмечен как {status_text}")

        # Перерисовываем страницу
        show_history_page(user_id, chat_id, current_page)

    except Exception as e:
        print(f"Mark seen error: {e}")
        bot.answer_callback_query(call.id, "❌ Ошибка сервера")


@bot.callback_query_handler(func=lambda call: call.data.startswith("history_period_"))
def handle_history_period(call: CallbackQuery) -> None:
    """
    Обрабатывает выбор периода для истории.
    """
    user_id = call.from_user.id
    chat_id = call.message.chat.id

    try:
        period = call.data.replace("history_period_", "")

        if period == "custom":
            # Запрашиваем конкретную дату
            bot.set_state(user_id, MyStates.waiting_for_history_date, chat_id)
            bot.edit_message_text(
                "📅 Введите дату в формате ДД.ММ.ГГГГ (например, 30.10.2025):",
                user_id,
                call.message.message_id,
            )
            bot.answer_callback_query(call.id)
            return

        # Для остальных периодов сразу загружаем историю
        load_history_by_period(user_id, chat_id, period, call.message.message_id)
        bot.answer_callback_query(call.id)

    except Exception as e:
        print(f"History period selection error: {e}")
        bot.answer_callback_query(call.id, "❌ Ошибка выбора периода")


@bot.callback_query_handler(func=lambda call: call.data == "change_period")
def handle_change_period(call: CallbackQuery) -> None:
    """
    Обрабатывает запрос на смену периода истории.
    """
    user_id = call.from_user.id
    chat_id = call.message.chat.id

    try:
        # Возвращаемся к выбору периода
        bot.set_state(user_id, MyStates.waiting_for_history_date, chat_id)

        # Вместо редактирования сообщения, отправляем новое и удаляем старое
        try:
            bot.delete_message(user_id, call.message.message_id)
        except Exception as e:
            # Логируем только нестандартные ошибки, игнорируем "message not found"
            if "message to delete not found" not in str(e).lower():
                print(f"Error deleting message {call.message.message_id}: {e}")

        bot.send_message(
            user_id,
            "📖 <b>История поиска</b>\n\n" "За какой период показать историю?",
            reply_markup=create_history_period_keyboard(),
            parse_mode="HTML",
        )

        bot.answer_callback_query(call.id)

    except Exception as e:
        print(f"Change period error: {e}")
        bot.answer_callback_query(call.id, "❌ Ошибка смены периода")
