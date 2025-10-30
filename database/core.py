from .common.models import db, create_models
from .utils.CRUD import CRUDInterface


# Инициализация базы данных
def initialize_database():
    db.connect()
    create_models()


# Создаем экземпляр CRUD интерфейса
crud = CRUDInterface()

# Инициализируем базу при импорте
initialize_database()
