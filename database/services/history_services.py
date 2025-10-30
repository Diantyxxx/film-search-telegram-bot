from datetime import datetime
from typing import List
from database.common.models import Film
from database.core import crud


class HistoryService:
    """
    Сервис для работы с историей поиска фильмов.
    """

    @staticmethod
    def save_search_to_history(
        user_id: int,
        username: str,
        first_name: str,
        film_data: dict,
        search_query: str,
        search_type: str,
    ) -> Film:
        """
        Сохраняет найденный фильм в историю поиска пользователя.
        """
        user = crud.get_or_create_user()(
            user_id=user_id,
            username=username,
            first_name=first_name,
            last_name=None,
        )

        film = crud.add_film_to_history()(
            user=user,
            film_data=film_data,
            search_query=search_query,
            search_type=search_type,
        )
        return film

    @staticmethod
    def get_user_search_history(user_id: int, limit: int = 10) -> List[Film]:
        """
        Получает историю поиска пользователя.
        """
        return crud.get_user_search_history()(user_id, limit)

    @staticmethod
    def toggle_film_seen_status(film_id: int) -> tuple[bool, bool]:
        """
        Переключает статус просмотра фильма.
        Returns: (успех, новый_статус)
        """
        film = crud.get_film_by_id()(film_id)
        if not film:
            return False, False

        new_status = not film.is_seen
        if new_status:
            success = crud.mark_film_as_seen()(film_id)
        else:
            success = crud.mark_film_as_unseen()(film_id)

        return success, new_status

    @staticmethod
    def get_user_search_history_by_date(
        user_id: int, start_date: datetime, end_date: datetime, limit: int = 50
    ) -> List[Film]:
        """
        Получает историю поиска пользователя за указанный период.
        """
        try:
            return crud.get_user_search_history_by_date()(
                user_id, start_date, end_date, limit
            )
        except Exception as e:
            print(f"Error getting user history by date: {e}")
            return []


# Создаем экземпляр сервиса для импорта
history_service = HistoryService()
