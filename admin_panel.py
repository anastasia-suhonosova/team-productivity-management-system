from PyQt6.QtWidgets import QWidget, QMessageBox, QTableWidgetItem, QPushButton, QHeaderView, QDialog, QVBoxLayout, \
    QFormLayout, QLineEdit, QComboBox, QDialogButtonBox, QHBoxLayout
from PyQt6 import uic
import os
import re
import sqlite3
from export_service import ExportService


class EditUserDialog(QDialog):
    def __init__(self, parent=None, user_data=None):
        super().__init__(parent)
        self.user_data = user_data
        self.setup_ui()

    def setup_ui(self):
        if hasattr(self, 'headerLabel'):
            self.headerLabel.setText(f"Добро пожаловать, Администратор!")

        # Загрузка начальных данных
        self.load_users()
        self.load_tasks()
        self.load_analytics()
        self.update_stats()
        self.setup_tables()
        self.populate_comboboxes()

        # ПОДКЛЮЧЕНИЕ СИГНАЛОВ - ДОБАВЬТЕ ВСЕ ЭТИ ПРОВЕРКИ:
        print("=== ПРОВЕРКА ПОДКЛЮЧЕНИЯ КНОПОК АДМИНИСТРАТОРА ===")

        # Основные кнопки
        if hasattr(self, 'create_task_btn'):
            self.create_task_btn.clicked.connect(self.create_task)
            print("DEBUG: Кнопка create_task_btn подключена")

        if hasattr(self, 'add_user_btn'):
            self.add_user_btn.clicked.connect(self.add_user)
            print("DEBUG: Кнопка add_user_btn подключена")

        if hasattr(self, 'logoutButton'):
            self.logoutButton.clicked.connect(self.logout)
            print("DEBUG: Кнопка logoutButton подключена")

        # ВАЖНО: КНОПКА ОБНОВЛЕНИЯ АНАЛИТИКИ
        if hasattr(self, 'refresh_analytics_btn'):
            print("DEBUG: Кнопка refresh_analytics_btn найдена, подключаем...")
            try:
                self.refresh_analytics_btn.clicked.disconnect()
            except:
                pass
            self.refresh_analytics_btn.clicked.connect(self.refresh_all_data)
            print("DEBUG: Кнопка refresh_analytics_btn подключена к refresh_all_data")
        else:
            print("DEBUG: ВНИМАНИЕ! Кнопка refresh_analytics_btn не найдена!")

        if hasattr(self, 'export_stats_btn'):
            self.export_stats_btn.clicked.connect(self.export_admin_stats)
            print("DEBUG: Кнопка export_stats_btn подключена")

        # Обновление при изменении периода
        if hasattr(self, 'analytics_period'):
            self.analytics_period.currentTextChanged.connect(self.on_analytics_period_changed)
            print("DEBUG: Обработчик периода аналитики подключен")

        # Горячие клавиши
        from PyQt6.QtGui import QKeySequence, QShortcut
        self.refresh_shortcut = QShortcut(QKeySequence("F5"), self)
        self.refresh_shortcut.activated.connect(self.refresh_all_data)
        print("DEBUG: Горячая клавиша F5 подключена")

        print("=== ЗАВЕРШЕНИЕ ПРОВЕРКИ КНОПОК ===\n")

    def check_ui_elements(self):
        """Проверка всех элементов UI администратора"""
        print("\n=== ПРОВЕРКА ЭЛЕМЕНТОВ UI АДМИНИСТРАТОРА ===")

        # Проверим все кнопки на вкладке аналитики
        if hasattr(self, 'tabAnalytics'):
            buttons = self.tabAnalytics.findChildren(QPushButton)
            print(f"Найдено кнопок на вкладке аналитики: {len(buttons)}")
            for btn in buttons:
                print(f"  Кнопка: {btn.objectName()} - текст: '{btn.text()}'")

        # Проверим комбобокс периода
        if hasattr(self, 'analytics_period'):
            print(f"Комбобокс периода: {self.analytics_period.objectName()}")
        else:
            print("Комбобокс периода не найден!")

        print("=== КОНЕЦ ПРОВЕРКИ UI ===\n")
    def get_data(self):
        return {
            'username': self.username_edit.text().strip(),
            'password': self.password_edit.text().strip(),
            'last_name': self.last_name_edit.text().strip(),
            'first_name': self.first_name_edit.text().strip(),
            'middle_name': self.middle_name_edit.text().strip(),
            'role': self.role_combo.currentData()
        }


class AdminPanel(QWidget):
    def __init__(self, db, user, app):
        super().__init__()
        self.db = db
        self.user = user
        self.app = app

        self.load_ui()
        self.setup_ui()

    def load_ui(self):
        try:
            if os.path.exists('admin_panel.ui'):
                uic.loadUi('admin_panel.ui', self)
            else:
                self.create_fallback_ui()
        except Exception as e:
            print(f"Error loading UI: {e}")
            self.create_fallback_ui()

    def create_fallback_ui(self):
        from PyQt6.QtWidgets import QVBoxLayout, QLabel, QLineEdit, QPushButton, QFormLayout, QGroupBox
        layout = QVBoxLayout()

        group_box = QGroupBox("Добавление пользователя")
        form_layout = QFormLayout()

        self.new_username = QLineEdit()
        self.new_password = QLineEdit()
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_last_name = QLineEdit()
        self.new_first_name = QLineEdit()
        self.new_middle_name = QLineEdit()

        form_layout.addRow("Логин:", self.new_username)
        form_layout.addRow("Пароль:", self.new_password)
        form_layout.addRow("Фамилия:", self.new_last_name)
        form_layout.addRow("Имя:", self.new_first_name)
        form_layout.addRow("Отчество:", self.new_middle_name)

        add_btn = QPushButton("Добавить пользователя")
        add_btn.clicked.connect(self.add_user)
        form_layout.addRow(add_btn)

        group_box.setLayout(form_layout)
        layout.addWidget(group_box)
        self.setLayout(layout)

    def setup_ui(self):
        if hasattr(self, 'headerLabel'):
            self.headerLabel.setText(f"Добро пожаловать, Администратор!")

        self.load_users()
        self.load_tasks()
        self.load_analytics()
        self.update_stats()
        self.setup_tables()
        self.populate_comboboxes()

        if hasattr(self, 'create_task_btn'):
            self.create_task_btn.clicked.connect(self.create_task)
        if hasattr(self, 'add_user_btn'):
            self.add_user_btn.clicked.connect(self.add_user)
        if hasattr(self, 'logoutButton'):
            self.logoutButton.clicked.connect(self.logout)
        if hasattr(self, 'refresh_analytics_btn'):
            self.refresh_analytics_btn.clicked.connect(self.load_analytics)
        if hasattr(self, 'export_stats_btn'):
            self.export_stats_btn.clicked.connect(self.export_admin_stats)

    def setup_tables(self):
        if hasattr(self, 'all_tasks_table'):
            try:
                header = self.all_tasks_table.horizontalHeader()
                header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
                self.all_tasks_table.setColumnWidth(0, 50)
                self.all_tasks_table.setColumnWidth(1, 250)
                self.all_tasks_table.setColumnWidth(2, 180)
                self.all_tasks_table.setColumnWidth(3, 120)
                self.all_tasks_table.setColumnWidth(4, 100)
                self.all_tasks_table.setColumnWidth(5, 120)
                self.all_tasks_table.setColumnWidth(6, 110)

                vertical_header = self.all_tasks_table.verticalHeader()
                vertical_header.setDefaultSectionSize(45)
                vertical_header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
            except Exception as e:
                print(f"Error setting up tasks table: {e}")

        if hasattr(self, 'users_table'):
            try:
                header = self.users_table.horizontalHeader()
                header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
                self.users_table.setColumnWidth(0, 50)
                self.users_table.setColumnWidth(1, 120)
                self.users_table.setColumnWidth(2, 120)
                self.users_table.setColumnWidth(3, 100)
                self.users_table.setColumnWidth(4, 120)
                self.users_table.setColumnWidth(5, 100)
                self.users_table.setColumnWidth(6, 120)
                self.users_table.setColumnWidth(7, 300)

                vertical_header = self.users_table.verticalHeader()
                vertical_header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
                vertical_header.setDefaultSectionSize(70)

            except Exception as e:
                print(f"Error setting up users table: {e}")

        if hasattr(self, 'analytics_table'):
            try:
                header = self.analytics_table.horizontalHeader()
                header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
                self.analytics_table.setColumnWidth(0, 60)
                self.analytics_table.setColumnWidth(1, 350)
                self.analytics_table.setColumnWidth(2, 150)
                self.analytics_table.setColumnWidth(3, 150)
                self.analytics_table.setColumnWidth(4, 120)
                self.analytics_table.setColumnWidth(5, 100)
            except Exception as e:
                print(f"Error setting up analytics table: {e}")

    def populate_comboboxes(self):
        try:
            if hasattr(self, 'task_assignee'):
                self.task_assignee.clear()
                users = self.db.get_all_users()
                employee_users = [user for user in users if user[5] == 'employee']
                for user in employee_users:
                    display_name = f"{user[2]} {user[3]} {user[4]}" if user[4] else f"{user[2]} {user[3]}"
                    self.task_assignee.addItem(display_name, user[0])

            if hasattr(self, 'task_priority'):
                self.task_priority.clear()
                priorities = ['Низкий', 'Средний', 'Высокий', 'Критический']
                for priority in priorities:
                    self.task_priority.addItem(priority)

            if hasattr(self, 'new_role'):
                self.new_role.clear()
                roles = ['admin', 'employee']
                role_display_names = {
                    'admin': 'Администратор',
                    'employee': 'Сотрудник'
                }
                for role in roles:
                    self.new_role.addItem(role_display_names[role], role)

        except Exception as e:
            print(f"Error populating comboboxes: {e}")

    def update_stats(self):
        try:
            if hasattr(self, 'totalTasksValue') and hasattr(self, 'completedTasksValue') and hasattr(self,
                                                                                                     'inProgressValue'):
                tasks = self.db.get_all_tasks()
                users = self.db.get_all_users()

                total_tasks = len(tasks)
                completed_tasks = 0
                in_progress = 0

                for task in tasks:
                    status = task[4] if len(task) > 4 else "Новая"
                    if status == 'Завершена':
                        completed_tasks += 1
                    elif status == 'В работе':
                        in_progress += 1

                self.totalTasksValue.setText(str(total_tasks))
                self.completedTasksValue.setText(str(completed_tasks))
                self.inProgressValue.setText(str(in_progress))

                employee_count = len([user for user in users if user[5] == 'employee'])
                if hasattr(self, 'teamMembersValue'):
                    self.teamMembersValue.setText(str(employee_count))

                print(f"DEBUG Admin Stats: Всего: {total_tasks}, Завершено: {completed_tasks}, В работе: {in_progress}")

        except Exception as e:
            print(f"Error updating admin stats: {e}")

    def load_tasks(self):
        if not hasattr(self, 'all_tasks_table'):
            return

        try:
            tasks = self.db.get_all_tasks()
            self.all_tasks_table.setRowCount(len(tasks))

            for row, task in enumerate(tasks):
                self.all_tasks_table.setItem(row, 0, QTableWidgetItem(str(task[0])))

                title = str(task[1]) if len(task) > 1 else "Без названия"
                if len(title) > 50:
                    title = title[:47] + "..."
                self.all_tasks_table.setItem(row, 1, QTableWidgetItem(title))

                if len(task) > 13:
                    last_name = task[11] if task[11] else ""
                    first_name = task[12] if task[12] else ""
                    middle_name = task[13] if task[13] else ""
                    assignee = f"{last_name} {first_name} {middle_name}".strip() if any(
                        [last_name, first_name, middle_name]) else "Не назначен"
                else:
                    assignee = "Не назначен"

                self.all_tasks_table.setItem(row, 2, QTableWidgetItem(assignee))

                status = str(task[5]) if len(task) > 5 else "Новая"
                self.all_tasks_table.setItem(row, 3, QTableWidgetItem(status))

                priority = str(task[4]) if len(task) > 4 else "Средний"
                self.all_tasks_table.setItem(row, 4, QTableWidgetItem(priority))

                deadline = str(task[6]) if len(task) > 6 and task[6] else ''
                if len(deadline) > 10:
                    deadline = deadline[:10]
                self.all_tasks_table.setItem(row, 5, QTableWidgetItem(deadline))

                delete_btn = QPushButton('Удалить')
                delete_btn.setFixedSize(90, 30)
                delete_btn.setToolTip('Удалить')
                delete_btn.clicked.connect(lambda checked, task_id=task[0]: self.delete_task(task_id))
                self.all_tasks_table.setCellWidget(row, 6, delete_btn)

        except Exception as e:
            print(f"Error loading tasks: {e}")

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh_all_data()

    def refresh_all_data(self):
        try:
            print("DEBUG: Обновление данных администратора...")
            self.load_tasks()
            self.load_users()
            self.load_analytics()
            self.update_stats()
            print("DEBUG: Все данные администратора обновлены")
        except Exception as e:
            print(f"Error refreshing admin data: {e}")

    def load_users(self):
        if not hasattr(self, 'users_table'):
            return

        try:
            users = self.db.get_all_users()
            self.users_table.setRowCount(len(users))

            for row, user in enumerate(users):
                self.users_table.setItem(row, 0, QTableWidgetItem(str(user[0])))
                self.users_table.setItem(row, 1, QTableWidgetItem(str(user[1])))
                self.users_table.setItem(row, 2, QTableWidgetItem(str(user[2])))
                self.users_table.setItem(row, 3, QTableWidgetItem(str(user[3])))
                self.users_table.setItem(row, 4, QTableWidgetItem(str(user[4])))

                role_display = {
                    'admin': 'Администратор',
                    'employee': 'Сотрудник'
                }
                role_value = role_display.get(user[5], user[5])
                self.users_table.setItem(row, 5, QTableWidgetItem(role_value))

                reg_date = str(user[6])[:10] if len(user) > 6 and user[6] else ''
                self.users_table.setItem(row, 6, QTableWidgetItem(reg_date))

                edit_btn = QPushButton('Редактировать')
                edit_btn.setFixedSize(130, 35)
                edit_btn.clicked.connect(lambda checked, user_id=user[0]: self.edit_user(user_id))

                delete_btn = QPushButton('Удалить')
                delete_btn.setFixedSize(100, 35)
                delete_btn.clicked.connect(lambda checked, user_id=user[0]: self.delete_user(user_id))

                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(10, 15, 10, 15)
                actions_layout.setSpacing(20)

                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(delete_btn)
                actions_layout.addStretch()

                self.users_table.setCellWidget(row, 7, actions_widget)

        except Exception as e:
            print(f"Error loading users: {e}")

    def edit_user(self, user_id):
        try:
            users = self.db.get_all_users()
            user_data = None
            for user in users:
                if user[0] == user_id:
                    user_data = user
                    break

            if not user_data:
                QMessageBox.warning(self, 'Ошибка', 'Пользователь не найден')
                return

            dialog = EditUserDialog(self, user_data)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                data = dialog.get_data()

                if not data['username'] or not data['last_name'] or not data['first_name']:
                    QMessageBox.warning(self, 'Ошибка', 'Заполните все обязательные поля')
                    return

                if not self.db.validate_username(data['username']):
                    QMessageBox.warning(self, 'Ошибка',
                                        'Логин должен содержать только латинские буквы, цифры и символы: _ - .')
                    return

                if not self.db.validate_name(data['last_name']) or not self.db.validate_name(data['first_name']):
                    QMessageBox.warning(self, 'Ошибка',
                                        'Фамилия и имя должны содержать только буквы, пробелы и дефисы')
                    return

                if data['middle_name'] and not self.db.validate_name(data['middle_name']):
                    QMessageBox.warning(self, 'Ошибка',
                                        'Отчество должно содержать только буквы, пробелы и дефисы')
                    return

                if self.db.update_user(user_id, data):
                    QMessageBox.information(self, 'Успех', 'Данные пользователя обновлены!')
                    self.load_users()
                    self.populate_comboboxes()
                else:
                    QMessageBox.warning(self, 'Ошибка', 'Не удалось обновить данные пользователя')

        except Exception as e:
            QMessageBox.warning(self, 'Ошибка', f'Ошибка при редактировании пользователя: {str(e)}')

    def delete_user(self, user_id):
        try:
            if user_id == self.user['id']:
                QMessageBox.warning(self, 'Ошибка', 'Нельзя удалить самого себя')
                return

            msg_box = QMessageBox()
            msg_box.setWindowTitle('Подтверждение')
            msg_box.setText(
                'Вы уверены, что хотите удалить этого пользователя?\nВсе задачи пользователя также будут удалены.')
            msg_box.setIcon(QMessageBox.Icon.Question)

            yes_button = msg_box.addButton("Да", QMessageBox.ButtonRole.YesRole)
            no_button = msg_box.addButton("Нет", QMessageBox.ButtonRole.NoRole)

            msg_box.setDefaultButton(no_button)

            msg_box.exec()

            if msg_box.clickedButton() == yes_button:
                if self.db.delete_user(user_id):
                    QMessageBox.information(self, 'Успех', 'Пользователь удален!')
                    self.load_users()
                    self.populate_comboboxes()
                    self.update_stats()
                else:
                    QMessageBox.warning(self, 'Ошибка', 'Не удалось удалить пользователя')

        except Exception as e:
            QMessageBox.warning(self, 'Ошибка', f'Ошибка при удалении пользователя: {str(e)}')

    def create_task(self):
        try:
            if not hasattr(self, 'task_title'):
                return
            title = self.task_title.text().strip()
            description = self.task_description.toPlainText().strip() if hasattr(self, 'task_description') else ''

            if not title:
                QMessageBox.warning(self, 'Ошибка', 'Введите название задачи')
                return
            assignee_id = self.task_assignee.currentData() if hasattr(self, 'task_assignee') else None
            priority = self.task_priority.currentText() if hasattr(self, 'task_priority') else 'Средний'
            deadline = self.task_deadline.date().toString('yyyy-MM-dd') if hasattr(self, 'task_deadline') else ''
            estimated_hours = self.task_estimated.value() if hasattr(self, 'task_estimated') else 8.0

            if not assignee_id:
                QMessageBox.warning(self, 'Ошибка', 'Выберите исполнителя')
                return

            task_id = self.db.create_task(title, description, assignee_id, priority, deadline, estimated_hours)

            if task_id:
                QMessageBox.information(self, 'Успех', 'Задача создана!')
                self.task_title.clear()
                if hasattr(self, 'task_description'):
                    self.task_description.clear()
                self.load_tasks()
                self.update_stats()
            else:
                QMessageBox.warning(self, 'Ошибка', 'Не удалось создать задачу')

        except Exception as e:
            QMessageBox.warning(self, 'Ошибка', f'Ошибка при создании задачи: {str(e)}')

    def add_user(self):
        try:
            username = self.new_username.text().strip() if hasattr(self, 'new_username') else ''
            password = self.new_password.text().strip() if hasattr(self, 'new_password') else ''
            last_name = self.new_last_name.text().strip() if hasattr(self, 'new_last_name') else ''
            first_name = self.new_first_name.text().strip() if hasattr(self, 'new_first_name') else ''
            middle_name = self.new_middle_name.text().strip() if hasattr(self, 'new_middle_name') else ''
            role_data = self.new_role.currentData() if hasattr(self, 'new_role') else 'employee'

            if not username or not password or not last_name or not first_name:
                QMessageBox.warning(self, 'Ошибка', 'Заполните все обязательные поля (Логин, Пароль, Фамилия, Имя)')
                return

            if not self.validate_username(username):
                QMessageBox.warning(self, 'Ошибка',
                                    'Логин должен содержать только латинские буквы, цифры и символы: _ - .')
                return

            if not self.validate_name(last_name) or not self.validate_name(first_name):
                QMessageBox.warning(self, 'Ошибка',
                                    'Фамилия и имя должны содержать только буквы, пробелы и дефисы')
                return

            if middle_name and not self.validate_name(middle_name):
                QMessageBox.warning(self, 'Ошибка',
                                    'Отчество должно содержать только буквы, пробелы и дефисы')
                return

            if not self.validate_password(password):
                QMessageBox.warning(self, 'Ошибка', 'Пароль должен содержать минимум 4 символа')
                return

            if self.db.add_user(username, password, last_name, first_name, middle_name, role_data):
                QMessageBox.information(self, 'Успех', 'Пользователь добавлен!')
                self.new_username.clear()
                self.new_password.clear()
                if hasattr(self, 'new_last_name'):
                    self.new_last_name.clear()
                if hasattr(self, 'new_first_name'):
                    self.new_first_name.clear()
                if hasattr(self, 'new_middle_name'):
                    self.new_middle_name.clear()
                self.load_users()
                self.populate_comboboxes()
                self.update_stats()
            else:
                QMessageBox.warning(self, 'Ошибка',
                                    'Пользователь с таким логином уже существует или неверный формат данных')

        except Exception as e:
            QMessageBox.warning(self, 'Ошибка', f'Ошибка при добавлении пользователя: {str(e)}')

    def delete_task(self, task_id):
        try:
            msg_box = QMessageBox()
            msg_box.setWindowTitle('Подтверждение')
            msg_box.setText('Вы уверены, что хотите удалить эту задачу?')
            msg_box.setIcon(QMessageBox.Icon.Question)

            yes_button = msg_box.addButton("Да", QMessageBox.ButtonRole.YesRole)
            no_button = msg_box.addButton("Нет", QMessageBox.ButtonRole.NoRole)

            msg_box.setDefaultButton(no_button)

            msg_box.exec()

            if msg_box.clickedButton() == yes_button:
                if self.db.delete_task(task_id):
                    QMessageBox.information(self, 'Успех', 'Задача удалена!')
                    self.load_tasks()  # обновление таблицы
                    self.update_stats()  # обновление статистики
                else:
                    QMessageBox.warning(self, 'Ошибка', 'Не удалось удалить задачу')

        except Exception as e:
            QMessageBox.warning(self, 'Ошибка', f'Ошибка при удалении задачи: {str(e)}')

    def load_analytics(self):
        if not hasattr(self, 'analytics_table'):
            return

        try:
            period_map = {'За день': 'day', 'За неделю': 'week', 'За месяц': 'month'}
            period_text = self.analytics_period.currentText() if hasattr(self, 'analytics_period') else 'За день'
            period = period_map.get(period_text, 'day')

            rating_data = self.db.get_employee_rating(period)
            self.analytics_table.setRowCount(len(rating_data))

            for row, data in enumerate(rating_data):
                for col in range(6):
                    if col == 0:
                        value = str(data[0])
                    elif col == 1:
                        value = data[1] if data[1] else "Нет данных"
                    elif col == 2:
                        completed_tasks = data[4] if len(data) > 4 and data[4] is not None else 0
                        total_tasks = data[2] if data[2] is not None else 0
                        value = f"{completed_tasks}/{total_tasks}"
                    elif col == 3:
                        efficiency = data[5] if len(data) > 5 and data[5] is not None else 0
                        value = f"{efficiency:.1f}%"
                    elif col == 4:
                        hours = data[3] if len(data) > 3 and data[3] is not None else 0
                        value = f"{hours:.1f}ч"
                    elif col == 5:
                        rating_value = float(data[6]) if len(data) > 6 and data[6] is not None else 0
                        value = f"{rating_value:.0f}"
                    else:
                        value = ""

                    item = QTableWidgetItem(value)
                    self.analytics_table.setItem(row, col, item)

        except Exception as e:
            print(f"Error loading analytics: {e}")
            QMessageBox.warning(self, 'Ошибка', 'Не удалось загрузить аналитику')

    def export_admin_stats(self):
        #экспорт общей статистики
        try:
            exporter = ExportService(self.db)
            filename = exporter.export_admin_stats()

            if filename:
                QMessageBox.information(self, 'Успех',
                                        f'Общая статистика экспортирована в файл:\n{filename}\n\n'
                                        f'Файл сохранен в папке "Загрузки".')
            else:
                QMessageBox.warning(self, 'Ошибка', 'Не удалось экспортировать статистику')

        except Exception as e:
            QMessageBox.warning(self, 'Ошибка', f'Ошибка при экспорте: {str(e)}')
    def logout(self):
        try:
            from login import LoginWindow
            self.close()
            self.login_window = LoginWindow(self.db, self.app)
            self.login_window.show()
        except Exception as e:
            print(f"Error during logout: {e}")
            self.close()

    def validate_username(self, username):
        pattern = r'^[a-zA-Z0-9_\-\.]+$'
        return bool(re.match(pattern, username))

    def validate_name(self, name):
        if not name:
            return True
        pattern = r'^[a-zA-Zа-яА-ЯёЁ\s\-]+$'
        return bool(re.match(pattern, name))

    def validate_password(self, password):
        return len(password) >= 4