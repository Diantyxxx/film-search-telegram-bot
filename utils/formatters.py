from datetime import datetime
from typing import Dict, Any


def create_film_caption(
    film: Dict[str, Any], current_page: int, total_pages: int
) -> str:
    """
    Форматирует информацию о фильме в HTML-разметку для отправки в Telegram.
    Создает структурированное описание с эмодзи, обрабатывает отсутствующие данные
    и добавляет пагинацию. Поддерживает обрезку длинных описаний.

    Args:
        film: Словарь с данными о фильме из API
        current_page: Текущий номер страницы (начинается с 0)
        total_pages: Общее количество страниц результатов

    Returns:
        Отформатированная строка с HTML-разметкой для caption
    """

    def get_value(value: Any, default="Неизвестно") -> Any:
        """Вспомогательная функция для безопасного получения значений с fallback"""
        return value if value not in [None, "", 0, []] else default

    # Извлекаем и обрабатываем данные фильма
    name = get_value(film.get("name"))
    description = get_value(film.get("description"))
    rating = get_value(film.get("rating", {}).get("kp"))
    year = get_value(film.get("year"))

    # Форматируем список жанров
    genres = film.get("genres", [])
    genres_text = (
        ", ".join([genre["name"] for genre in genres if genre.get("name")])
        if genres
        else "Неизвестно"
    )

    age_rating = get_value(film.get("ageRating"))

    # Обрезаем длинные описания для соответствия лимитам Telegram
    if description and len(description) > 500:
        description = description[:500] + "..."

    # Формируем финальное описание с HTML-разметкой
    caption = (
        f"<b>🎬 {name}</b>\n"
        "────────────────────────\n"
        f"<b>Описание:</b>\n"
        f"{description}\n\n"
        f"⭐ <b>Рейтинг КП:</b> {rating}\n"
        f"🎭 <b>Год производства:</b> {year}\n"
        f"🎪 <b>Жанры:</b> {genres_text}\n"
        f"🔞 <b>Возрастной рейтинг:</b> {age_rating}\n\n"
        f"📄 <i>Страница {current_page + 1}/{total_pages}</i>"
    )

    return caption


def create_film_history_caption(
    film_data: dict, current_page: int, total_pages: int, period_text: str = None
) -> str:
    """
    Форматирует информацию об одном фильме из истории поиска.

    Args:
        film_data: Словарь с данными фильма
        current_page: Текущий номер страницы (начинается с 0)
        total_pages: Общее количество фильмов в истории
        period_text: Период, за который запрашивается история

    Returns:
        Отформатированная строка с информацией о фильме
    """

    def get_value(value, default: str = "Неизвестно") -> str:
        return value if value not in [None, "", 0, []] else default

    name = get_value(film_data.get("name"))
    description = get_value(film_data.get("description"))
    year = get_value(film_data.get("year"))
    rating = get_value(film_data.get("rating"))
    genres = get_value(film_data.get("genres"))
    age_rating = get_value(film_data.get("age_rating"))
    is_seen = film_data.get("is_seen", False)

    # Обрезаем длинные описания для соответствия лимитам Telegram
    if description and len(description) > 500:
        description = description[:500] + "..."

    # Добавляем эмодзи просмотра
    seen_emoji = "✅" if is_seen else "👀"

    # Форматируем дату
    date_str = "Неизвестно"
    if film_data.get("date"):
        try:
            date_obj = datetime.fromisoformat(film_data["date"])
            date_str = date_obj.strftime("%d.%m.%Y %H:%M")
        except (ValueError, TypeError) as e:
            print(f"Error parsing date {film_data['date']}: {e}")
            date_str = "Неизвестно"

    # Добавляем информацию о периоде в заголовок
    period_info = f" | 📅 {period_text}" if period_text else ""

    caption = (
        f"📖 <b>История поиска{period_info}</b>\n"
        "────────────────────────\n"
        f"📅 <i>Дата поиска:</i> {date_str}\n"
        "────────────────────────\n"
        f"{seen_emoji} <b>🎬 {name}</b>\n"
        "────────────────────────\n"
        f"<b>Описание:</b>\n"
        f"{description}\n\n"
        f"⭐ <b>Рейтинг КП:</b> {rating}\n"
        f"🎭 <b>Год производства:</b> {year}\n"
        f"🎪 <b>Жанры:</b> {genres}\n"
        f"🔞 <b>Возрастной рейтинг:</b> {age_rating}\n\n"
        f"📄 <i>Фильм {current_page + 1}/{total_pages}</i>"
    )

    return caption
