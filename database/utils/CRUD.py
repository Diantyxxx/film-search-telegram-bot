from datetime import datetime
from typing import Optional, List, Dict, Any, Callable
from ..common.models import User, Film


def get_or_create_user(
    user_id: int, username: str, first_name: str, last_name: str = None
) -> User:
    """Получает или создает пользователя"""
    user, created = User.get_or_create(
        user_id=user_id,
        defaults={
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
        },
    )
    return user


def add_film_to_history(
    user: User, film_data: Dict[str, Any], search_query: str, search_type: str
) -> Film:
    """Добавляет фильм в историю поиска"""

    # Обеспечиваем значения по умолчанию для обязательных полей
    name = film_data.get("name", "Неизвестно")
    if not name or name.strip() == "" or name == "None":
        name = "Без названия"

    # Обеспечиваем search_query
    if not search_query:
        if search_type == "low_budget":
            search_query = "низкобюджетные фильмы"
        elif search_type == "high_budget":
            search_query = "высокобюджетные фильмы"
        else:
            search_query = f"поиск по {search_type}"

    film = Film.create(
        user=user,
        name=name,
        description=film_data.get("description", ""),
        rating=film_data.get("rating", {}).get("kp"),
        year=film_data.get("year"),
        genres=", ".join([genre["name"] for genre in film_data.get("genres", [])]),
        age_rating=film_data.get("ageRating"),
        poster_url=film_data.get("poster", {}).get("url"),
        search_query=search_query,
        search_type=search_type,
    )
    return film


# noinspection PyUnresolvedReferences
def get_user_search_history(user_id: int, limit: int = 10) -> List[Film]:
    """Получает историю поиска пользователя"""
    return (
        Film.select()
        .join(User)
        .where(User.user_id == user_id)
        .order_by(Film.date.desc())
        .limit(limit)
    )


# noinspection PyUnresolvedReferences
def get_user_search_history_by_date(
    user_id: int, start_date: datetime, end_date: datetime, limit: int = 50
) -> List[Film]:
    """
    Получает историю поиска пользователя за указанный период.
    """
    try:
        query = (
            Film.select()
            .join(User)
            .where(
                (User.user_id == user_id)
                & (Film.date >= start_date)
                & (Film.date < end_date)
            )
            .order_by(Film.date.desc())
        )

        if limit:
            query = query.limit(limit)

        return list(query)
    except Exception as e:
        print(f"Error getting user history by date: {e}")
        return []


def mark_film_as_seen(film_id: int) -> bool:
    """Отмечает фильм как просмотренный"""
    film = Film.get_or_none(Film.film_id == film_id)
    if film:
        film.is_seen = True
        film.save()
        return True
    return False


def mark_film_as_unseen(film_id: int) -> bool:
    """Снимает отметку о просмотре"""
    film = Film.get_or_none(Film.film_id == film_id)
    if film:
        film.is_seen = False
        film.save()
        return True
    return False


def get_film_by_id(film_id: int) -> Optional[Film]:
    """Получает фильм по ID"""
    return Film.get_or_none(Film.film_id == film_id)


class CRUDInterface:
    """
    Фасад для доступа к операциям с базой данных.

    Предоставляет статические методы для получения функций работы с данными.
    Используется для инкапсуляции логики доступа к данным и обеспечения
    единой точки входа для операций CRUD.
    """

    @staticmethod
    def get_or_create_user() -> Callable:
        """
        Возвращает функцию для получения или создания пользователя.

        Returns:
            Функция get_or_create_user
        """
        return get_or_create_user

    @staticmethod
    def add_film_to_history() -> Callable:
        """
        Возвращает функцию для добавления фильма в историю поиска.

        Returns:
            Функция add_film_to_history
        """
        return add_film_to_history

    @staticmethod
    def get_user_search_history() -> Callable:
        """
        Возвращает функцию для получения истории поиска пользователя.

        Returns:
            Функция get_user_search_history
        """
        return get_user_search_history

    @staticmethod
    def get_user_search_history_by_date() -> Callable:
        """
        Возвращает функцию для получения истории поиска за период.

        Returns:
            Функция get_user_search_history_by_date
        """
        return get_user_search_history_by_date

    @staticmethod
    def mark_film_as_seen() -> Callable:
        """
        Возвращает функцию для отметки фильма как просмотренного.

        Returns:
            Функция mark_film_as_seen
        """
        return mark_film_as_seen

    @staticmethod
    def mark_film_as_unseen() -> Callable:
        """
        Возвращает функцию для снятия отметки о просмотре фильма.

        Returns:
            Функция mark_film_as_unseen
        """
        return mark_film_as_unseen

    @staticmethod
    def get_film_by_id() -> Callable:
        """
        Возвращает функцию для получения фильма по ID.

        Returns:
            Функция get_film_by_id
        """
        return get_film_by_id
