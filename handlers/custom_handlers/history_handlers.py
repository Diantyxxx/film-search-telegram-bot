from datetime import datetime, timedelta
from telebot.types import Message
from database.services.history_services import history_service
from keyboards.inline.custom_keyboards import (
    create_history_keyboard,
    create_history_period_keyboard,
)
from loader import bot
from states.states import MyStates
from utils.formatters import create_film_history_caption


@bot.message_handler(commands=["history"])
def show_history(message: Message) -> None:
    """
    Обработчик команды /history.
    Предлагает выбрать период для показа истории.
    """
    user_id = message.from_user.id
    chat_id = message.chat.id

    try:
        # Устанавливаем состояние выбора даты
        bot.set_state(user_id, MyStates.waiting_for_history_date, chat_id)

        bot.send_message(
            user_id,
            "📖 <b>История поиска</b>\n\n" "За какой период показать историю?",
            reply_markup=create_history_period_keyboard(),
            parse_mode="HTML",
        )

    except Exception as e:
        print(f"History period selection error: {e}")
        bot.reply_to(message, "❌ Ошибка загрузки истории.")


def load_history_by_period(
    user_id: int, chat_id: int, period: str, message_id: int = None
) -> None:
    """
    Загружает историю по выбранному периоду.
    """
    try:
        # Определяем даты для фильтрации
        end_date = datetime.now()

        if period == "today":
            start_date = end_date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = start_date + timedelta(days=1)
            period_text = "сегодня"
        elif period == "yesterday":
            start_date = end_date - timedelta(days=1)
            start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = start_date + timedelta(days=1)
            period_text = "вчера"
        elif period == "week":
            start_date = end_date - timedelta(days=7)
            period_text = "последние 7 дней"
        elif period == "month":
            start_date = end_date - timedelta(days=30)
            period_text = "последние 30 дней"
        else:  # all
            start_date = None
            period_text = "все время"

        # Получаем историю с фильтрацией по дате
        if start_date:
            all_history = history_service.get_user_search_history_by_date(
                user_id, start_date, end_date, limit=100
            )
        else:
            all_history = history_service.get_user_search_history(user_id, limit=100)

        if not all_history:
            message_text = (
                f"📭 <b>История поиска за {period_text} пуста</b>\n\n"
                f"За период с {start_date.strftime('%d.%m.%Y') if start_date else 'начала'} "
                f"по {end_date.strftime('%d.%m.%Y')} не найдено ни одного поиска.\n\n"
                "Начните поиск фильмов с помощью команды /search, "
                "и здесь появится история ваших запросов! 🎬"
            )
            if message_id:
                bot.edit_message_text(
                    message_text,
                    user_id,
                    message_id,
                    parse_mode="HTML",
                )
            else:
                bot.send_message(
                    user_id,
                    message_text,
                    parse_mode="HTML",
                )
            bot.delete_state(user_id, chat_id)
            return

        # Конвертируем в словари
        history_data = []
        for film in all_history:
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

        # Сохраняем в состоянии
        with bot.retrieve_data(user_id, chat_id) as data:
            data["history"] = history_data
            data["history_page"] = 0
            data["history_period"] = period_text  # Сохраняем период для отображения
            # СОХРАНЯЕМ ДАТЫ ДЛЯ ПЕРЕЗАГРУЗКИ
            if start_date and end_date:
                data["history_start_date"] = start_date
                data["history_end_date"] = end_date
            else:
                # Очищаем даты если загружаем всю историю
                data.pop("history_start_date", None)
                data.pop("history_end_date", None)

        # Устанавливаем состояние показа истории
        bot.set_state(user_id, MyStates.showing_history, chat_id)

        # Удаляем сообщение с выбором периода если есть
        if message_id:
            try:
                bot.delete_message(user_id, message_id)
            except Exception as e:
                # Логируем только нестандартные ошибки, игнорируем "message not found"
                if "message to delete not found" not in str(e).lower():
                    print(f"Error deleting message {message_id}: {e}")

        # Показываем первый фильм
        show_history_page(user_id, chat_id, 0)

    except Exception as e:
        print(f"Error loading history by period: {e}")
        bot.send_message(user_id, "❌ Ошибка загрузки истории.")


def show_history_page(user_id: int, chat_id: int, page_num: int) -> None:
    """
    Показывает один фильм из истории поиска с пагинацией.
    """
    try:
        with bot.retrieve_data(user_id, chat_id) as data:
            if "history" not in data:
                return

            all_history = data["history"]

            if page_num < 0 or page_num >= len(all_history):
                return

            film_data = all_history[page_num]

            # Получаем последний ID сообщения для удаления
            last_message_id = data.get("last_history_message_id")

            # Удаляем предыдущее сообщение (если есть)
            if last_message_id:
                try:
                    bot.delete_message(user_id, last_message_id)
                except Exception as e:
                    if "message to delete not found" not in str(e).lower():
                        print(f"Error deleting message: {e}")

            # Форматируем caption
            period_text = data.get("history_period")
            caption = create_film_history_caption(
                film_data, page_num, len(all_history), period_text
            )

            # Создаем клавиатуру
            keyboard = create_history_keyboard(
                page_num,
                len(all_history),
                [film_data["film_id"]],
                film_data.get("is_seen", False),  # Передаем текущий статус
            )

            # Отправляем сообщение
            if film_data.get("poster_url"):
                msg = bot.send_photo(
                    chat_id=user_id,
                    photo=film_data["poster_url"],
                    caption=caption,
                    reply_markup=keyboard,
                    parse_mode="HTML",
                )
            else:
                msg = bot.send_message(
                    user_id, caption, reply_markup=keyboard, parse_mode="HTML"
                )

            # Сохраняем ID сообщения
            data["last_history_message_id"] = msg.message_id
            data["history_page"] = page_num

    except Exception as e:
        print(f"ERROR in show_history_page: {e}")
        bot.send_message(
            user_id, "❌ Ошибка при отображении истории.", parse_mode="HTML"
        )


@bot.message_handler(state=MyStates.waiting_for_history_date)
def handle_custom_date_input(message: Message) -> None:
    """
    Обрабатывает ввод конкретной даты пользователем.
    """
    user_id = message.from_user.id
    chat_id = message.chat.id

    try:
        date_text = message.text.strip()

        # Проверяем, что ввод содержит только цифры и точки
        if not all(c.isdigit() or c == "." for c in date_text):
            bot.send_message(
                user_id,
                "❌ Неверный формат даты.\n"
                "Введите дату в формате ДД.ММ.ГГГГ (например, 30.10.2025):",
            )
            return

        # Парсим дату
        try:
            input_date = datetime.strptime(date_text, "%d.%m.%Y")
            start_date = input_date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = start_date + timedelta(days=1)
            period_text = input_date.strftime("%d.%m.%Y")

            # Проверяем, что дата не в будущем
            if input_date > datetime.now():
                bot.send_message(
                    user_id,
                    "❌ Нельзя выбрать будущую дату.\n"
                    "Введите дату в формате ДД.ММ.ГГГГ (например, 30.10.2025):",
                )
                return

        except ValueError:
            bot.send_message(
                user_id,
                "❌ Неверный формат даты.\n"
                "Введите дату в формате ДД.ММ.ГГГГ (например, 30.10.2025):",
            )
            return

        # Загружаем историю за выбранную дату
        load_history_by_custom_date(user_id, chat_id, start_date, end_date, period_text)

    except Exception as e:
        print(f"Custom date input error: {e}")
        bot.send_message(user_id, "❌ Ошибка обработки даты.")


def load_history_by_custom_date(
    user_id: int,
    chat_id: int,
    start_date: datetime,
    end_date: datetime,
    period_text: str,
) -> None:
    """
    Загружает историю за конкретную дату.
    """
    try:
        # Получаем историю за конкретную дату
        all_history = history_service.get_user_search_history_by_date(
            user_id, start_date, end_date, limit=100
        )

        if not all_history:
            message_text = (
                f"📭 <b>История поиска за {period_text} пуста</b>\n\n"
                f"За указанную дату не найдено ни одного поиска.\n\n"
                "Начните поиск фильмов с помощью команды /search, "
                "и здесь появится история ваших запросов! 🎬"
            )
            bot.send_message(
                user_id,
                message_text,
                parse_mode="HTML",
            )
            bot.delete_state(user_id, chat_id)
            return

        # Конвертируем и сохраняем в состоянии
        history_data = []
        for film in all_history:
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

        with bot.retrieve_data(user_id, chat_id) as data:
            data["history"] = history_data
            data["history_page"] = 0
            data["history_period"] = f"{period_text}"
            # СОХРАНЯЕМ ДАТЫ
            data["history_start_date"] = start_date
            data["history_end_date"] = end_date

        bot.set_state(user_id, MyStates.showing_history, chat_id)
        show_history_page(user_id, chat_id, 0)

    except Exception as e:
        print(f"Error loading custom date history: {e}")
        bot.send_message(user_id, "❌ Ошибка загрузки истории.")
