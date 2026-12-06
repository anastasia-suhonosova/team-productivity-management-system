import sqlite3
from datetime import datetime, date
from typing import List, Tuple, Optional
import hashlib
import re
import os


class Database:
    def __init__(self, db_name='task_management.db'):
        self.db_name = db_name
        print(f"Инициализация базы данных: {os.path.abspath(self.db_name)}")
        self.init_database()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(30) NOT NULL UNIQUE,
                password VARCHAR(30) NOT NULL,
                last_name VARCHAR(50),
                first_name VARCHAR(50),
                middle_name VARCHAR(50),
                role VARCHAR(30) NOT NULL,
                created_date VARCHAR (30) DEFAULT CURRENT_TIMESTAMP 
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS task (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(100) NOT NULL,
                description VARCHAR(1000),
                priority VARCHAR(50) NOT NULL,
                status VARCHAR(30) DEFAULT 'Новая',
                deadline VARCHAR (30),
                estimated_hours FLOAT(24),
                actual_hours FLOAT(24) DEFAULT 0,
                created_date VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
                completed_date VARCHAR(30),
                started_date VARCHAR (30),
                user_id INTEGER,
                project_id INTEGER,
                FOREIGN KEY (user_id) REFERENCES user (id),
                FOREIGN KEY (project_id) REFERENCES project (id)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS project (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(50) NOT NULL,
                description VARCHAR(1000),
                status VARCHAR(30) DEFAULT 'Активный',
                created_date VARCHAR (30) DEFAULT CURRENT_TIMESTAMP,
                deadline VARCHAR (30)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS work_session (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER,
                user_id INTEGER,
                start_time VARCHAR (30) DEFAULT CURRENT_TIMESTAMP,
                end_time VARCHAR (50),
                duration FLOAT,
                FOREIGN KEY (task_id) REFERENCES task (id),
                FOREIGN KEY (user_id) REFERENCES user (id)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tag (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(50) NOT NULL UNIQUE,
                created_date VARCHAR(30) DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS task_tag (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                tag_id INTEGER NOT NULL,
                assigned_date VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES task (id) ON DELETE CASCADE,
                FOREIGN KEY (tag_id) REFERENCES tag (id) ON DELETE CASCADE,
                UNIQUE(task_id, tag_id)
            )
        ''')

        #создание администратора по умолчанию если пользователей нет
        cursor.execute("SELECT COUNT(*) FROM user")
        if cursor.fetchone()[0] == 0:
            self.create_default_admin(cursor)

        conn.commit()
        conn.close()
        print("База данных успешно инициализирована")

    def create_default_admin(self, cursor):
        cursor.execute(
            "INSERT INTO user (username, password, last_name, first_name, middle_name, role) VALUES (?, ?, ?, ?, ?, ?)",
            ('admin', self.hash_password('admin123'), 'Администратор', 'Системы', '', 'admin')
        )
        print("Создан администратор по умолчанию: admin / admin123")

    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def validate_username(self, username: str) -> bool:
        pattern = r'^[a-zA-Z0-9_\-\.]+$'
        return bool(re.match(pattern, username))

    def validate_name(self, name: str) -> bool:
        pattern = r'^[a-zA-Zа-яА-ЯёЁ\s\-]+$'
        return bool(re.match(pattern, name))

    def validate_password(self, password: str) -> bool:
        return len(password) >= 4

    def get_user(self, username: str, password: str) -> Optional[dict]:
        conn = self.get_connection()
        cursor = conn.cursor()

        hashed_password = self.hash_password(password)
        cursor.execute(
            "SELECT id, username, last_name, first_name, middle_name, role FROM user WHERE username = ? AND password = ?",
            (username, hashed_password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            return {
                'id': user[0],
                'username': user[1],
                'last_name': user[2] or '',
                'first_name': user[3] or '',
                'middle_name': user[4] or '',
                'role': user[5],
                'fullname': f"{user[2] or ''} {user[3] or ''} {user[4] or ''}".strip()
            }
        return None #если нн найден

    def add_user(self, username: str, password: str, last_name: str, first_name: str,
                 middle_name: str, role: str) -> bool:
        try:
            if not self.validate_username(username):
                return False

            if not self.validate_name(last_name) or not self.validate_name(first_name):
                return False

            if middle_name and not self.validate_name(middle_name):
                return False

            if not self.validate_password(password):
                return False

            conn = self.get_connection()
            cursor = conn.cursor()

            hashed_password = self.hash_password(password)
            cursor.execute( #добавляем в бд
                "INSERT INTO user (username, password, last_name, first_name, middle_name, role) VALUES (?, ?, ?, ?, ?, ?)",
                (username, hashed_password, last_name, first_name, middle_name, role)
            )

            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
        except Exception as e:
            print(f"Error adding user: {e}")
            return False

    def get_all_users(self) -> List[Tuple]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, last_name, first_name, middle_name, role, created_date FROM user ORDER BY id")
        users = cursor.fetchall()
        conn.close()
        return users

    def create_task(self, title: str, description: str, user_id: int,
                    priority: str, deadline: str, estimated_hours: float) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO task (title, description, user_id, priority, deadline, estimated_hours)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, description, user_id, priority, deadline, estimated_hours))

        task_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return task_id

    def get_all_tasks(self) -> List[Tuple]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT t.*, u.last_name, u.first_name, u.middle_name
            FROM task t 
            LEFT JOIN user u ON t.user_id = u.id 
            ORDER BY t.created_date DESC
        ''')
        tasks = cursor.fetchall()
        conn.close()
        return tasks

    def get_user_tasks(self, user_id: int) -> List[Tuple]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, title, status, priority, deadline, estimated_hours, actual_hours
            FROM task 
            WHERE user_id = ? 
            ORDER BY created_date DESC
        ''', (user_id,))
        tasks = cursor.fetchall()
        conn.close()
        return tasks

    def get_task_by_id(self, task_id: int) -> Optional[Tuple]:
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            # Упрощенный запрос - берем только данные задачи
            cursor.execute('''
                SELECT id, title, description, priority, status, deadline, 
                       estimated_hours, actual_hours, created_date, completed_date,
                       started_date, user_id
                FROM task 
                WHERE id = ?
            ''', (task_id,))

            task = cursor.fetchone()
            conn.close()

            if task:
                print(f"DEBUG: Задача {task_id} найдена - {task[1]}")  # Отладка
                return task
            else:
                print(f"DEBUG: Задача {task_id} не найдена в базе")
                return None
        except Exception as e:
            print(f"Error getting task by id {task_id}: {e}")
            return None

    def start_task(self, task_id: int) -> bool:
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute(
                "UPDATE task SET status = 'В работе', started_date = ? WHERE id = ?",
                (datetime.now().isoformat(), task_id)
            )

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error starting task: {e}")
            return False

    def complete_task(self, task_id: int) -> bool:
        try: #завершение задачи
            conn = self.get_connection()
            cursor = conn.cursor()
            #изменение статуса и запись вреся завершения
            cursor.execute(
                "UPDATE task SET status = 'Завершена', completed_date = ? WHERE id = ?",
                (datetime.now().isoformat(), task_id)
            )

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error completing task: {e}")
            return False

    def update_task_time(self, task_id: int, hours: float) -> bool:
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute( #обновление времени над задачей
                "UPDATE task SET actual_hours = actual_hours + ? WHERE id = ?",
                (hours, task_id)
            )

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error updating task time: {e}")
            return False

    def delete_task(self, task_id: int) -> bool:
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute("DELETE FROM task WHERE id = ?", (task_id,))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error deleting task: {e}")
            return False
            #общее время работы сотрудника
    def get_user_total_time(self, user_id: int) -> float:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COALESCE(SUM(actual_hours), 0) FROM task WHERE user_id = ?",
            (user_id,)
        )
        total_time = cursor.fetchone()[0] or 0
        conn.close()
        return float(total_time)

    def get_employee_rating(self, period: str = 'day') -> List[Tuple]:
        conn = self.get_connection()
        cursor = conn.cursor()

        # Убираем сложные условия периода - считаем ВСЕ задачи
        query = '''
            SELECT 
                u.last_name || ' ' || u.first_name || 
                CASE WHEN u.middle_name IS NOT NULL AND u.middle_name != '' 
                     THEN ' ' || u.middle_name ELSE '' END as full_name,
                COUNT(t.id) as total_tasks,
                COALESCE(SUM(t.actual_hours), 0) as total_hours,
                COUNT(CASE WHEN t.status = 'Завершена' THEN 1 END) as completed_tasks,
                CASE 
                    WHEN COUNT(t.id) > 0 THEN 
                        ROUND((COUNT(CASE WHEN t.status = 'Завершена' THEN 1 END) * 100.0 / COUNT(t.id)), 1)
                    ELSE 0 
                END as efficiency,
                ROUND(
                    (COUNT(CASE WHEN t.status = 'Завершена' THEN 1 END) * 0.6 +
                     (CASE WHEN COUNT(t.id) > 0 
                          THEN (COUNT(CASE WHEN t.status = 'Завершена' THEN 1 END) * 100.0 / COUNT(t.id)) * 0.4 / 100 
                          ELSE 0 END)
                    ) * 10, 1
                ) as rating
            FROM user u
            LEFT JOIN task t ON u.id = t.user_id
            WHERE u.role = 'employee'
            GROUP BY u.id, u.last_name, u.first_name, u.middle_name
            ORDER BY rating DESC, completed_tasks DESC
        '''

        cursor.execute(query)
        rating_data = cursor.fetchall()
        conn.close()

        result = []
        for i, data in enumerate(rating_data, 1):
            result.append((i,) + data)

        return result

    def update_user(self, user_id: int, user_data: dict) -> bool:
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            if user_data['password']:
                hashed_password = self.hash_password(user_data['password'])
                cursor.execute('''
                    UPDATE user 
                    SET username = ?, password = ?, last_name = ?, first_name = ?, middle_name = ?, role = ?
                    WHERE id = ?
                ''', (
                    user_data['username'],
                    hashed_password,
                    user_data['last_name'],
                    user_data['first_name'],
                    user_data['middle_name'],
                    user_data['role'],
                    user_id
                ))
            else:
                cursor.execute('''
                    UPDATE user 
                    SET username = ?, last_name = ?, first_name = ?, middle_name = ?, role = ?
                    WHERE id = ?
                ''', (
                    user_data['username'],
                    user_data['last_name'],
                    user_data['first_name'],
                    user_data['middle_name'],
                    user_data['role'],
                    user_id
                ))

            conn.commit()
            conn.close()
            return True

        except sqlite3.IntegrityError:
            return False
        except Exception as e:
            print(f"Error updating user: {e}")
            return False

    def delete_user(self, user_id: int) -> bool:
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute("DELETE FROM task WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM user WHERE id = ?", (user_id,))

            conn.commit()
            conn.close()
            return True

        except Exception as e:
            print(f"Error deleting user: {e}")
            return False

    def get_user_detailed_tasks(self, user_id: int) -> List[Tuple]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, title, description, status, priority, deadline, 
                   estimated_hours, actual_hours, created_date, completed_date
            FROM task 
            WHERE user_id = ? 
            ORDER BY created_date DESC
        ''', (user_id,))
        tasks = cursor.fetchall()
        conn.close()
        return tasks