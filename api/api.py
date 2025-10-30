from typing import Any, Dict
import requests
from config_data.config import API_KEY, API_BASE_URL


def api_request(endpoint: str, params: Dict[str, Any] = None) -> requests.Response:
    """
    Выполняет базовый запрос к API Кинопоиска.

    Args:
        endpoint: Конечная точка API (например, "movie/search")
        params: Параметры запроса для фильтрации результатов

    Returns:
        Response: Объект ответа от API

    Raises:
        requests.RequestException: При ошибках сетевого запроса
    """
    if params is None:
        params = {}

    headers = {
        "X-API-KEY": API_KEY,
        "accept": "application/json",
    }
    try:
        response = requests.get(
            f"{API_BASE_URL}/{endpoint}", params=params, headers=headers
        )
        response.raise_for_status()  # Вызовет исключение для 4xx/5xx статусов
        return response
    except requests.RequestException as e:
        print(f"API request error: {e}")
        raise


def search_by_name(query: str, limit: int, page: int = 1) -> list:
    """
    Ищет фильмы и сериалы по названию.

    Args:
        query: Поисковый запрос (название фильма или сериала)
        limit: Количество возвращаемых результатов
        page: Номер страницы для пагинации (по умолчанию 1)

    Returns:
        list: Список найденных фильмов/сериалов или пустой список при отсутствии результатов
    """
    response = api_request(
        "movie/search", params={"page": page, "limit": limit, "query": query}
    )
    return response.json().get("docs", [])


def search_by_rating(rating: str, genre: str, limit: int, page: int = 1) -> list:
    """
    Ищет фильмы по рейтингу Кинопоиска с опциональной фильтрацией по жанру.

    Args:
        rating: Минимальный рейтинг для поиска
        genre: Жанр для фильтрации (если "any" или пустая строка - без фильтра)
        limit: Количество возвращаемых результатов
        page: Номер страницы для пагинации (по умолчанию 1)

    Returns:
        list: Список найденных фильмов или пустой список при отсутствии результатов
    """
    params = {
        "page": page,
        "limit": limit,
        "rating.kp": rating,
    }
    if genre and genre != "any":
        params["genres.name"] = genre

    response = api_request("movie", params=params)
    return response.json().get("docs", [])


def search_by_budget(budget_type: str, genre: str, limit: int, page: int = 1) -> list:
    """
    Ищет фильмы по бюджету с опциональной фильтрацией по жанру.

    Args:
        budget_type: Тип бюджета ("low" для низкого, "high" для высокого)
        genre: Жанр для фильтрации (если "any" или пустая строка - без фильтра)
        limit: Количество возвращаемых результатов
        page: Номер страницы для пагинации (по умолчанию 1)

    Returns:
        list: Список найденных фильмов или пустой список при отсутствии результатов

    Note:
        Низкий бюджет: 0-30 млн рублей
        Высокий бюджет: 80-500 млн рублей
    """
    params: Dict[str, Any] = {
        "page": page,
        "limit": limit,
    }

    if budget_type == "low":
        params["budget.value"] = "0-30000000"
    else:
        params["budget.value"] = "80000000-500000000"

    if genre and genre != "any":
        params["genres.name"] = genre

    response = api_request("movie", params=params)
    results = response.json().get("docs", [])

    return results
