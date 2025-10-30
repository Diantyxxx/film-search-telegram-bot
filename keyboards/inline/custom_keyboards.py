from typing import List
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton


def create_genres_keyboard() -> InlineKeyboardMarkup:
    """
    Создает клавиатуру для выбора жанра фильма.

    Returns:
        Клавиатура с кнопками популярных жанров и опцией "Любой жанр"
    """
    genres = [
        "комедия",
        "драма",
        "боевик",
        "фантастика",
        "ужасы",
        "триллер",
        "мелодрама",
        "детектив",
        "приключения",
        "фэнтези",
        "мультфильм",
        "биография",
        "вестерн",
        "история",
        "документальный",
    ]

    keyboard = InlineKeyboardMarkup(row_width=3)

    # Добавляем кнопки жанров
    buttons = [
        InlineKeyboardButton(genre.capitalize(), callback_data=f"genre_{genre}")
        for genre in genres
    ]
    keyboard.add(*buttons)

    # Кнопка "Любой жанр"
    keyboard.row(InlineKeyboardButton("🎭 Любой жанр", callback_data="genre_any"))

    return keyboard


def create_count_keyboard() -> InlineKeyboardMarkup:
    """
    Создает клавиатуру для выбора количества отображаемых результатов.

    Returns:
        Клавиатура с вариантами количества фильмов (1, 3, 5, 10)
    """
    keyboard = InlineKeyboardMarkup(row_width=2)

    counts = [1, 3, 5, 10]

    # Создаем список кнопок и добавляем все сразу
    buttons = [
        InlineKeyboardButton(f"📊 {count}", callback_data=f"count_{count}")
        for count in counts
    ]
    keyboard.add(*buttons)

    return keyboard


def create_navigation_keyboard(
    current_page: int, total_pages: int, search_type: str
) -> InlineKeyboardMarkup:
    """
    Создает клавиатуру навигации по результатам поиска.

    Args:
        current_page: Текущий номер страницы (начинается с 0)
        total_pages: Общее количество страниц с результатами
        search_type: Тип поиска для идентификации в callback данных

    Returns:
        Клавиатура с кнопками навигации и управления поиском
    """
    keyboard = InlineKeyboardMarkup(row_width=2)

    row_buttons = []

    # Кнопки навигации
    if current_page > 0:
        prev_data = f"{search_type}_prev_{current_page}"
        row_buttons.append(InlineKeyboardButton("⬅️ Назад", callback_data=prev_data))

    if current_page < total_pages - 1:
        next_data = f"{search_type}_next_{current_page}"
        row_buttons.append(InlineKeyboardButton("Вперед ➡️", callback_data=next_data))

    if row_buttons:
        keyboard.row(*row_buttons)

    keyboard.row(InlineKeyboardButton("🔄 Новый поиск", callback_data="search_new"))

    return keyboard


def gen_markup() -> InlineKeyboardMarkup:
    """
    Создает основную клавиатуру выбора метода поиска.

    Returns:
        Клавиатура с четырьмя способами поиска фильмов
    """
    button_1 = InlineKeyboardButton(text="По названию", callback_data="name")
    button_2 = InlineKeyboardButton(text="По рейтингу", callback_data="rating")
    button_3 = InlineKeyboardButton(
        text="С низким бюджетом", callback_data="low_budget"
    )
    button_4 = InlineKeyboardButton(
        text="С высоким бюджетом", callback_data="high_budget"
    )
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(button_1, button_2, button_3, button_4)
    return keyboard


def create_history_period_keyboard() -> InlineKeyboardMarkup:
    """
    Создает клавиатуру для выбора периода истории поиска.

    Returns:
        Клавиатура с кнопками выбора периода
    """
    keyboard = InlineKeyboardMarkup(row_width=2)

    periods = [
        ("📅 Сегодня", "today"),
        ("📅 Вчера", "yesterday"),
        ("📅 Последние 7 дней", "week"),
        ("📅 Последние 30 дней", "month"),
        ("📅 Все время", "all"),
        ("📅 Выбрать дату", "custom"),
    ]

    buttons = []
    for text, period in periods:
        buttons.append(
            InlineKeyboardButton(text, callback_data=f"history_period_{period}")
        )
    keyboard.add(*buttons)

    return keyboard


def create_history_keyboard(
    current_page: int,
    total_pages: int,
    film_ids: List[int] = None,
    is_seen: bool = False,
) -> InlineKeyboardMarkup:
    """
    Создает клавиатуру навигации для истории поиска.

    Returns:
        Клавиатура с кнопками навигации по истории
    """
    keyboard = InlineKeyboardMarkup(row_width=2)

    row_buttons = []

    # Кнопки навигации
    if current_page > 0:
        row_buttons.append(
            InlineKeyboardButton("⬅️ Назад", callback_data="history_prev")
        )

    if current_page < total_pages - 1:
        row_buttons.append(
            InlineKeyboardButton("Вперед ➡️", callback_data="history_next")
        )

    if row_buttons:
        keyboard.row(*row_buttons)

    # Кнопки для отметки просмотра
    if film_ids:
        button_text = (
            "❌ Отметить непросмотренным" if is_seen else "✅ Отметить просмотренным"
        )
        for film_id in film_ids:
            keyboard.row(
                InlineKeyboardButton(button_text, callback_data=f"mark_seen_{film_id}")
            )

    # Кнопка смены периода
    keyboard.row(
        InlineKeyboardButton("📅 Изменить период", callback_data="change_period")
    )

    return keyboard
