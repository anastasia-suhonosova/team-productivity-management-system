from PyQt6.QtWidgets import QWidget, QMessageBox, QLineEdit
from PyQt6 import uic
import os

class LoginWindow(QWidget):
    def __init__(self, db, app):
        super().__init__()
        self.db = db
        self.app = app

        self.load_ui()
        self.setup_ui()

    def load_ui(self):
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            ui_path = os.path.join(current_dir, 'auth_window.ui')

            if os.path.exists(ui_path):
                uic.loadUi(ui_path, self)
            else:
                self.create_fallback_ui()
        except Exception as e:
            print(f"Error loading UI: {e}")
            self.create_fallback_ui()

    def create_fallback_ui(self):
        from PyQt6.QtWidgets import QVBoxLayout, QLineEdit, QPushButton, QCheckBox
        layout = QVBoxLayout()

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Логин")
        layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password_input)

        self.show_password_checkbox = QCheckBox("Показать пароль")
        self.show_password_checkbox.toggled.connect(self.toggle_password_visibility)
        layout.addWidget(self.show_password_checkbox)

        login_btn = QPushButton("Войти")
        login_btn.clicked.connect(self.handle_login)
        layout.addWidget(login_btn)

        self.setLayout(layout)

    def setup_ui(self):
        if hasattr(self, 'loginButton'):
            self.loginButton.clicked.connect(self.handle_login)
        if hasattr(self, 'passwordInput'):
            self.passwordInput.returnPressed.connect(self.handle_login)
        if hasattr(self, 'showPasswordCheckbox'):
            self.showPasswordCheckbox.toggled.connect(self.toggle_password_visibility)

    def toggle_password_visibility(self, checked):
        if hasattr(self, 'passwordInput'):
            password_input = self.passwordInput
        else:
            password_input = self.password_input

        if checked:
            password_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            password_input.setEchoMode(QLineEdit.EchoMode.Password)

    def handle_login(self):
        try:
            if hasattr(self, 'usernameInput'):
                username = self.usernameInput.text().strip()
            else:
                username = self.username_input.text().strip()
            if hasattr(self, 'passwordInput'):
                password = self.passwordInput.text().strip()
            else:
                password = self.password_input.text().strip()
            if not username or not password:
                QMessageBox.warning(self, 'Ошибка', 'Введите логин и пароль')
                return
            import re
            if not re.match(r'^[a-zA-Z0-9_\-\.]+$', username):
                QMessageBox.warning(self, 'Ошибка', 'Логин содержит недопустимые символы')
                return

            user = self.db.get_user(username, password)
            if user:
                self.hide()
                if user['role'] == 'admin':
                    from admin_panel import AdminPanel
                    self.admin_panel = AdminPanel(self.db, user, self.app)
                    self.admin_panel.show()
                else:
                    from employee_panel import EmployeePanel
                    self.employee_panel = EmployeePanel(self.db, user, self.app)
                    self.employee_panel.show()
            else:
                QMessageBox.warning(self, 'Ошибка', 'Неверный логин или пароль')
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка авторизации: {str(e)}')