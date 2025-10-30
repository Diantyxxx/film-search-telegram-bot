from datetime import datetime
from peewee import (
    SqliteDatabase,
    Model,
    CharField,
    IntegerField,
    AutoField,
    ForeignKeyField,
    BooleanField,
    FloatField,
    TextField,
    DateTimeField,
)
from config_data.config import DB_PATH

# Инициализация подключения к SQLite базе данных
db = SqliteDatabase(DB_PATH)


class BaseModel(Model):
    """
    Абстрактная базовая модель для всех моделей приложения.

    Attributes:
        Meta.database: Общее подключение к базе данных для всех наследников
    """

    class Meta:
        database: SqliteDatabase = db


class User(BaseModel):
    """
    Модель пользователя Telegram.

    Attributes:
        user_id (int): Уникальный идентификатор пользователя в Telegram (первичный ключ)
        username (str, optional): Юзернейм пользователя в Telegram
        first_name (str): Имя пользователя (обязательное поле)
        last_name (str, optional): Фамилия пользователя
    """

    user_id: int = IntegerField(primary_key=True)
    username: str | None = CharField(null=True)
    first_name: str = CharField()
    last_name: str | None = CharField(null=True)


class Film(BaseModel):
    """
    Модель фильма в истории поиска пользователя.

    Attributes:
        film_id (int): Автоинкрементный идентификатор фильма (первичный ключ)
        user (User): Ссылка на пользователя, выполнившего поиск (внешний ключ)
        date (datetime): Дата и время поиска (по умолчанию - текущее время)
        name (str): Название фильма
        description (str, optional): Описание фильма
        rating (float, optional): Рейтинг фильма
        year (int, optional): Год выпуска фильма
        genres (str): Строка с перечислением жанров фильма
        age_rating (int, optional): Возрастной рейтинг
        poster_url (str, optional): URL постера фильма
        search_query (str): Поисковый запрос пользователя
        search_type (str): Тип поиска (по названию, рейтингу и т.д.)
        is_seen (bool): Отметка о просмотре фильма (по умолчанию False)
    """

    film_id: int = AutoField()
    user: User = ForeignKeyField(User, backref="films")
    date: datetime = DateTimeField(default=datetime.now)
    name: str = CharField()
    description: str | None = TextField(null=True)
    rating: float | None = FloatField(null=True)
    year: int | None = IntegerField(null=True)
    genres: str = CharField()
    age_rating: int | None = IntegerField(null=True)
    poster_url: str | None = CharField(null=True)
    search_query: str = CharField()
    search_type: str = CharField()
    is_seen: bool = BooleanField(default=False)

    def __str__(self) -> str:
        """
        Строковое представление объекта Film.

        Returns:
            str: Строка в формате "дата: название (год)"
        """
        return f"{self.date}: {self.name} ({self.year})"


def create_models() -> None:
    """
    Создает таблицы в базе данных для всех моделей-наследников BaseModel.

    Выполняет создание таблиц в транзакции. Используется при инициализации приложения.
    """
    with db:
        db.create_tables(BaseModel.__subclasses__())
