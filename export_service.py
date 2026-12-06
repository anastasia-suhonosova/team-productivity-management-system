import os
from datetime import datetime
from database import Database


class ExportService:
    def __init__(self, db):
        self.db = db
        self.downloads_path = self.get_downloads_path()

    def get_downloads_path(self):
        #пути к папке Загрузки
        try:
            #для Windows
            if os.name == 'nt':
                import ctypes
                from ctypes import wintypes, windll

                CSIDL_DOWNLOADS = 5  #константа для папки Загрузки

                buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
                windll.shell32.SHGetFolderPathW(None, CSIDL_DOWNLOADS, None, 0, buf)
                return buf.value
            else:
                #для Linux и Mac
                home = os.path.expanduser("~")
                downloads = os.path.join(home, 'Downloads')
                if os.path.exists(downloads):
                    return downloads
                else:
                    # если папка Downloads не найдена используем домашнюю директорию
                    return home
        except Exception:
            # если ошибка используем текущую директорию
            return os.getcwd()

    def export_user_stats(self, user_data, filename=None):
        #экспорт личной статистики сотрудника
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                first_name = user_data.get('first_name', 'user')
                filename = f"статистика_{first_name}_{timestamp}.txt"

            #полный путь к файлу в папке Загрузки
            full_path = os.path.join(self.downloads_path, filename)

            user_id = user_data['id']
            tasks = self.db.get_user_detailed_tasks(user_id)
            total_time = self.db.get_user_total_time(user_id)

            with open(full_path, 'w', encoding='utf-8') as file:
                file.write("=" * 50 + "\n")
                file.write("ПЕРСОНАЛЬНАЯ СТАТИСТИКА\n")
                file.write("=" * 50 + "\n")

                file.write(
                    f"Сотрудник: {user_data.get('last_name', '')} {user_data.get('first_name', '')} {user_data.get('middle_name', '')}\n")
                file.write(f"Должность: Сотрудник\n")
                file.write(f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n")
                file.write(f"Файл сохранен: {full_path}\n")
                file.write("\n")

                file.write("ОБЩАЯ СТАТИСТИКА:\n")
                file.write("-" * 30 + "\n")
                total_tasks = len(tasks)
                completed = len([t for t in tasks if t[3] == 'Завершена'])
                in_progress = len([t for t in tasks if t[3] == 'В работе'])
                new_tasks = len([t for t in tasks if t[3] == 'Новая'])

                file.write(f"Всего задач: {total_tasks}\n")
                file.write(f"Завершено: {completed}\n")
                file.write(f"В работе: {in_progress}\n")
                file.write(f"Новых: {new_tasks}\n")
                file.write(f"Отработано часов: {total_time:.1f}\n")

                if total_tasks > 0:
                    completion_rate = (completed / total_tasks) * 100
                    file.write(f"Процент выполнения: {completion_rate:.1f}%\n")
                file.write("\n")

                file.write("ДЕТАЛЬНАЯ ИНФОРМАЦИЯ ПО ЗАДАЧАМ:\n")
                file.write("-" * 40 + "\n")

                for i, task in enumerate(tasks, 1):
                    file.write(f"\nЗАДАЧА #{i}\n")
                    file.write(f"ID: {task[0]}\n")
                    file.write(f"Название: {task[1]}\n")

                    if task[2]:
                        file.write(f"Описание: {task[2]}\n")

                    status_icon = self._get_status_icon(task[3])
                    file.write(f"Статус: {status_icon} {task[3]}\n")

                    file.write(f"Приоритет: {task[4]}\n")

                    if task[5]:
                        file.write(f"Дедлайн: {task[5][:10]}\n")

                    file.write(f"Плановое время: {task[6]:.1f} ч\n")
                    file.write(f"Фактическое время: {task[7]:.1f} ч\n")

                    if task[8]:
                        file.write(f"Дата создания: {task[8][:10]}\n")

                    if task[9] and task[3] == 'Завершена':
                        file.write(f"Дата завершения: {task[9][:10]}\n")

                file.write("\n" + "=" * 50 + "\n")
                file.write("СВОДКА ПО ПРИОРИТЕТАМ:\n")
                file.write("-" * 30 + "\n")

                priorities = {}
                for task in tasks:
                    priority = task[4]
                    if priority not in priorities:
                        priorities[priority] = 0
                    priorities[priority] += 1

                for priority, count in priorities.items():
                    file.write(f"{priority}: {count} задач\n")

            return full_path

        except Exception as e:
            print(f"Ошибка при экспорте статистики: {e}")
            return None

    def export_admin_stats(self, filename=None):
        #экспорт общей статистики
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"общая_статистика_{timestamp}.txt"

            #полный путь к файлу в папке Загрузки
            full_path = os.path.join(self.downloads_path, filename)

            users = self.db.get_all_users()
            tasks = self.db.get_all_tasks()
            rating_data = self.db.get_employee_rating('month')

            with open(full_path, 'w', encoding='utf-8') as file:
                file.write("=" * 60 + "\n")
                file.write("ОБЩАЯ СТАТИСТИКА СИСТЕМЫ\n")
                file.write("=" * 60 + "\n")
                file.write(f"Дата формирования: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n")
                file.write(f"Файл сохранен: {full_path}\n")
                file.write("\n")

                file.write("ОБЩАЯ СТАТИСТИКА СИСТЕМЫ:\n")
                file.write("-" * 35 + "\n")

                total_tasks = len(tasks)
                completed_tasks = len([t for t in tasks if len(t) > 5 and t[5] == 'Завершена'])
                in_progress_tasks = len([t for t in tasks if len(t) > 5 and t[5] == 'В работе'])
                employee_count = len([u for u in users if u[5] == 'employee'])
                admin_count = len([u for u in users if u[5] == 'admin'])

                file.write(f"Всего задач в системе: {total_tasks}\n")
                file.write(f"Завершено задач: {completed_tasks}\n")
                file.write(f"Задач в работе: {in_progress_tasks}\n")
                file.write(f"Новых задач: {total_tasks - completed_tasks - in_progress_tasks}\n")
                file.write(f"Всего сотрудников: {employee_count}\n")
                file.write(f"Администраторов: {admin_count}\n")
                file.write(f"Всего пользователей: {len(users)}\n")
                file.write("\n")

                file.write("РЕЙТИНГ СОТРУДНИКОВ (за месяц):\n")
                file.write("-" * 40 + "\n")

                for i, row in enumerate(rating_data, 1):
                    if i > 10:
                        break

                    place = row[0]
                    employee = row[1]
                    total_tasks_emp = row[2]
                    total_hours = row[3] if len(row) > 3 else 0
                    completed = row[4] if len(row) > 4 else 0
                    efficiency = row[5] if len(row) > 5 else 0
                    rating = row[6] if len(row) > 6 else 0

                    file.write(f"{place}. {employee}\n")
                    file.write(
                        f"   Задачи: {completed}/{total_tasks_emp} | Часы: {total_hours:.1f} | Эффективность: {efficiency:.1f}% | Рейтинг: {rating:.0f}\n")

                file.write("\n")

                file.write("РАСПРЕДЕЛЕНИЕ ЗАДАЧ ПО СТАТУСАМ:\n")
                file.write("-" * 35 + "\n")

                status_stats = {}
                for task in tasks:
                    status = task[4] if len(task) > 4 else "Новая"
                    if status not in status_stats:
                        status_stats[status] = 0
                    status_stats[status] += 1

                for status, count in status_stats.items():
                    percentage = (count / total_tasks) * 100 if total_tasks > 0 else 0
                    file.write(f"{status}: {count} задач ({percentage:.1f}%)\n")

                file.write("\n")

                file.write("РАСПРЕДЕЛЕНИЕ ЗАДАЧ ПО ПРИОРИТЕТАМ:\n")
                file.write("-" * 40 + "\n")

                priority_stats = {}
                for task in tasks:
                    priority = task[3] if len(task) > 3 else "Средний"
                    if priority not in priority_stats:
                        priority_stats[priority] = 0
                    priority_stats[priority] += 1

                for priority, count in priority_stats.items():
                    percentage = (count / total_tasks) * 100 if total_tasks > 0 else 0
                    file.write(f"{priority}: {count} задач ({percentage:.1f}%)\n")

            return full_path

        except Exception as e:
            print(f"Ошибка при экспорте общей статистики: {e}")
            return None

    def _get_status_icon(self, status):
        icons = {
            'Завершена': '✓',
            'В работе': '→',
            'Новая': '○'
        }
        return icons.get(status, '○')