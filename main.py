
import sys

from PyQt6.QtWidgets import QApplication
from database import Database
from login import LoginWindow


def main():
    # Создаём приложение
    app = QApplication(sys.argv)

    # Подключаем базу данных
    db = Database()

    # Создаём окно авторизации
    login_window = LoginWindow(db, app)

    # Показываем окно
    login_window.show()

    # Запускаем приложение
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
