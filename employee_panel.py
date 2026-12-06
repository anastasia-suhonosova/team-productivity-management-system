from PyQt6.QtWidgets import QWidget, QMessageBox, QTableWidgetItem, QPushButton, QHeaderView
from PyQt6 import uic
from PyQt6.QtCore import QTimer, QTime
import os
from export_service import ExportService


class EmployeePanel(QWidget):
    def __init__(self, db, user, app):
        super().__init__()
        self.db = db
        self.user = user
        self.app = app
        self.current_task_id = None
        self.timer = QTimer()
        self.elapsed_time = QTime(0, 0, 0)
        self.is_timer_running = False

        self.load_ui()
        self.setup_ui()

    def load_ui(self):
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            ui_path = os.path.join(current_dir, 'employee_panel.ui')

            if os.path.exists(ui_path):
                uic.loadUi(ui_path, self)
            else:
                self.create_fallback_ui()
        except Exception as e:
            print(f"Error loading UI: {e}")
            self.create_fallback_ui()

    def create_fallback_ui(self):
        from PyQt6.QtWidgets import QVBoxLayout, QLabel
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Employee Panel - UI file not found"))
        self.setLayout(layout)

    def setup_ui(self):
        if hasattr(self, 'headerLabel'):
            self.headerLabel.setText(f"Добро пожаловать, {self.user.get('first_name', 'Сотрудник')}!")

        self.timer.timeout.connect(self.update_timer)
        self.load_my_tasks()
        self.update_stats()
        self.load_rating()
        self.setup_tables()

        if hasattr(self, 'start_btn'):
            self.start_btn.clicked.connect(self.start_timer) #старт таймера
        if hasattr(self, 'stop_btn'):
            self.stop_btn.clicked.connect(self.pause_timer) #пауза
        if hasattr(self, 'complete_btn'):
            self.complete_btn.clicked.connect(self.complete_task) #завершение
        if hasattr(self, 'logoutButton'):
            self.logoutButton.clicked.connect(self.logout) #кнопка выхода
        if hasattr(self, 'refresh_rating_btn'):
            self.refresh_rating_btn.clicked.connect(self.load_rating) # обновление рейтинга
        if hasattr(self, 'export_my_stats_btn'):
            self.export_my_stats_btn.clicked.connect(self.export_my_stats) #экспорт
        #чтобы кнопки оставались неактивными до выбора задачи
        if hasattr(self, 'start_btn'):
            self.start_btn.setEnabled(False)
        if hasattr(self, 'stop_btn'):
            self.stop_btn.setEnabled(False)
        if hasattr(self, 'complete_btn'):
            self.complete_btn.setEnabled(False)

    def setup_tables(self):
        if hasattr(self, 'my_tasks_table'):
            try:
                header = self.my_tasks_table.horizontalHeader()
                header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
                self.my_tasks_table.setColumnWidth(0, 80)
                self.my_tasks_table.setColumnWidth(1, 350)
                self.my_tasks_table.setColumnWidth(2, 150)
                self.my_tasks_table.setColumnWidth(3, 120)
                self.my_tasks_table.setColumnWidth(4, 150)
                self.my_tasks_table.setColumnWidth(5, 125)

                vertical_header = self.my_tasks_table.verticalHeader()
                vertical_header.setDefaultSectionSize(45)
                vertical_header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
            except Exception as e:
                print(f"Error setting up tasks table: {e}")

        if hasattr(self, 'rating_table'):
            try:
                header = self.rating_table.horizontalHeader()
                header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
                self.rating_table.setColumnWidth(0, 80)
                self.rating_table.setColumnWidth(1, 350)
                self.rating_table.setColumnWidth(2, 150)
                self.rating_table.setColumnWidth(3, 150)
                self.rating_table.setColumnWidth(4, 150)
                self.rating_table.setColumnWidth(5, 100)
            except Exception as e:
                print(f"Error setting up rating table: {e}")

    def update_stats(self):
        try:
            if hasattr(self, 'myTasksValue') and hasattr(self, 'completedValue') and hasattr(self, 'inProgressValue'):
                tasks = self.db.get_user_tasks(self.user['id']) #все задачи пользователя

                my_tasks = len(tasks)
                completed = 0
                in_progress = 0

                for task in tasks:
                    status = task[2]
                    if status == 'Завершена':
                        completed += 1
                    elif status == 'В работе':
                        in_progress += 1

                self.myTasksValue.setText(str(my_tasks))
                self.completedValue.setText(str(completed))
                self.inProgressValue.setText(str(in_progress))

                total_time = self.db.get_user_total_time(self.user['id'])
                if hasattr(self, 'workTimeValue'):
                    self.workTimeValue.setText(f"{total_time:.1f}ч") #общее время работы

        except Exception as e:
            print(f"Error updating stats: {e}")

    def load_my_tasks(self):
        if not hasattr(self, 'my_tasks_table'):
            return

        try:
            tasks = self.db.get_user_tasks(self.user['id'])
            self.my_tasks_table.setRowCount(len(tasks))

            for row, task in enumerate(tasks):
                self.my_tasks_table.setItem(row, 0, QTableWidgetItem(str(task[0])))

                title = str(task[1])
                if len(title) > 50:
                    title = title[:47] + "..."
                self.my_tasks_table.setItem(row, 1, QTableWidgetItem(title))

                self.my_tasks_table.setItem(row, 2, QTableWidgetItem(str(task[2])))
                self.my_tasks_table.setItem(row, 3, QTableWidgetItem(str(task[3])))

                deadline = str(task[4]) if task[4] else ''
                if len(deadline) > 10:
                    deadline = deadline[:10]
                self.my_tasks_table.setItem(row, 4, QTableWidgetItem(deadline))

                select_btn = QPushButton('Выбрать')
                select_btn.setFixedSize(100, 30)
                select_btn.clicked.connect(lambda _, task_id=task[0]: self.select_task(task_id))
                self.my_tasks_table.setCellWidget(row, 5, select_btn)

        except Exception as e:
            print(f"Error loading tasks: {e}")

    def select_task(self, task_id):
        try:
            task = self.db.get_task_by_id(task_id)
            if task:
                status = task[4] if len(task) > 4 else "Новая"
                if status == 'Завершена':
                    QMessageBox.information(self, 'Информация', 'Эта задача уже завершена')
                    return

                self.current_task_id = task_id
                self.elapsed_time = QTime(0, 0, 0) #сброс таймер
                self.update_task_info(task) #обновление информации о задачи
                self.update_timer_display() #обновление таймера

                if hasattr(self, 'start_btn'):
                    self.start_btn.setEnabled(True)
                if hasattr(self, 'complete_btn'):
                    self.complete_btn.setEnabled(True)

        except Exception as e:
            print(f"Error selecting task: {e}")
            QMessageBox.warning(self, 'Ошибка', 'Не удалось выбрать задачу')

    def update_task_info(self, task):
        if hasattr(self, 'current_task_info'):
            task_title = task[1] if len(task) > 1 else "Без названия"
            task_description = task[2] if len(task) > 2 else "Нет описания"
            task_priority = task[3] if len(task) > 3 else "Не указан"
            task_status = task[4] if len(task) > 4 else "Новая"
            task_deadline = task[5][:10] if len(task) > 5 and task[5] else 'Не указан'

            info_text = f"{task_title}\nОписание: {task_description}\nПриоритет: {task_priority}\nДедлайн: {task_deadline}\nСтатус: {task_status}"
            self.current_task_info.setText(info_text)

    def start_timer(self):
        if self.current_task_id and not self.is_timer_running:
            if self.db.start_task(self.current_task_id):
                self.timer.start(1000)
                self.is_timer_running = True
                if hasattr(self, 'start_btn'):
                    self.start_btn.setEnabled(False)
                if hasattr(self, 'stop_btn'):
                    self.stop_btn.setEnabled(True)

                self.load_my_tasks()
                self.update_stats()

    def pause_timer(self):  #основка таймера
        if self.is_timer_running:
            self.timer.stop()
            self.is_timer_running = False
            if hasattr(self, 'start_btn'):
                self.start_btn.setEnabled(True)
            if hasattr(self, 'stop_btn'):
                self.stop_btn.setEnabled(False)

    def update_timer(self):
        self.elapsed_time = self.elapsed_time.addSecs(1)
        self.update_timer_display()

    def update_timer_display(self):
        if hasattr(self, 'task_timer_label'):
            time_str = self.elapsed_time.toString("hh:mm:ss")
            self.task_timer_label.setText(time_str)

    def complete_task(self):
        if self.current_task_id:
            try:
                if self.is_timer_running:
                    self.pause_timer()

                total_seconds = self.elapsed_time.hour() * 3600 + self.elapsed_time.minute() * 60 + self.elapsed_time.second()
                hours = total_seconds / 3600

                if self.db.update_task_time(self.current_task_id, hours) and self.db.complete_task(
                        self.current_task_id):
                    QMessageBox.information(self, 'Успех', 'Задача завершена!')
                    self.reset_task_ui()
                    self.load_my_tasks()
                    self.update_stats()
                    self.load_rating()
                else:
                    QMessageBox.warning(self, 'Ошибка', 'Не удалось завершить задачу')

            except Exception as e:
                QMessageBox.warning(self, 'Ошибка', f'Ошибка при завершении задачи: {str(e)}')

    def reset_task_ui(self):
        self.current_task_id = None
        self.elapsed_time = QTime(0, 0, 0)
        self.timer.stop()
        self.is_timer_running = False

        if hasattr(self, 'current_task_info'):
            self.current_task_info.setText("Нет активной задачи\nВыберите задачу из списка чтобы начать работу")

        self.update_timer_display()
        if hasattr(self, 'start_btn'):
            self.start_btn.setEnabled(False)
        if hasattr(self, 'stop_btn'):
            self.stop_btn.setEnabled(False)
        if hasattr(self, 'complete_btn'):
            self.complete_btn.setEnabled(False)

    def load_rating(self):
        if not hasattr(self, 'rating_table'):
            return

        try:
            period_map = {'За день': 'day', 'За неделю': 'week', 'За месяц': 'month'}
            period_text = self.rating_period.currentText() if hasattr(self, 'rating_period') else 'За день'
            period = period_map.get(period_text, 'day')

            rating_data = self.db.get_employee_rating(period)
            self.rating_table.setRowCount(len(rating_data))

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
                        hours = data[3] if len(data) > 3 and data[3] is not None else 0
                        value = f"{hours:.1f}ч"
                    elif col == 4:
                        efficiency = data[5] if len(data) > 5 and data[5] is not None else 0
                        value = f"{efficiency:.1f}%"
                    elif col == 5:
                        rating_value = float(data[6]) if len(data) > 6 and data[6] is not None else 0
                        value = f"{rating_value:.0f}"
                    else:
                        value = ""

                    item = QTableWidgetItem(value)
                    self.rating_table.setItem(row, col, item)

        except Exception as e:
            print(f"Error loading rating: {e}")

    def export_my_stats(self):
        """Экспорт персональной статистики сотрудника"""
        try:
            exporter = ExportService(self.db)
            filename = exporter.export_user_stats(self.user)

            if filename:
                QMessageBox.information(self, 'Успех',
                                        f'Ваша статистика экспортирована в файл:\n{filename}\n\n'
                                        f'Файл сохранен в папке с программой.')
            else:
                QMessageBox.warning(self, 'Ошибка', 'Не удалось экспортировать статистику')

        except Exception as e:
            QMessageBox.warning(self, 'Ошибка', f'Ошибка при экспорте: {str(e)}')

    def logout(self):
        try:
            if self.is_timer_running:
                self.pause_timer()

            from login import LoginWindow
            self.login_window = LoginWindow(self.db, self.app)
            self.login_window.show()
            self.close()
        except Exception as e:
            print(f"Error during logout: {e}")
            self.close()