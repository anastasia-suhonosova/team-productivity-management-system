# Team Productivity Management System

A desktop application prototype for task coordination and basic productivity tracking in a small IT team. It was developed as an individual academic/personal project using Python, PyQt6 and SQLite.

## Problem

Managers and team members need a shared place to organize assignments, monitor task status and understand how work is progressing. This prototype brings basic task management and employee-level summaries into one desktop application.

## Features

### Administrator
- Create, edit and delete employee accounts.
- Create tasks and assign them to employees.
- Set task priority, deadline and estimated effort.
- View task lists and team-level summary information.
- View an employee ranking based on task completion data.
- Export a team statistics report to a text file.

### Employee
- View assigned tasks and their statuses.
- Start and pause a task timer, then complete a task.
- Track accumulated time recorded against tasks.
- View personal task statistics and the employee ranking.
- Export personal statistics to a text file.

## Tech stack

- **Python** — application logic
- **PyQt6** — desktop user interface
- **SQLite** — local relational database
- **SQL** — data retrieval, aggregation and reporting
- **Qt Designer UI files** — interface layouts

## Database structure

The database initialization code defines six tables:

- `user` — accounts and roles
- `task` — task details, assignment, status, deadlines and time estimates
- `project` — project metadata
- `work_session` — planned structure for work-session records
- `tag` — task tags
- `task_tag` — many-to-many task/tag relation

## Run locally

1. Install Python 3.10 or later.
2. Clone or download this repository.
3. Open a terminal in the project directory.
4. (Recommended) Create and activate a virtual environment.
5. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Start the application from the project directory:

   ```bash
   python main.py
   ```

The application creates a local SQLite database file (`task_management.db`) on first launch.

## Demo access

On first launch, the current prototype creates a local demo administrator account:

- **Username:** `admin`
- **Password:** `admin123`

Use this account only with local demo data. Do not use the application to store real personal, employee or confidential information.

## Project notes and current limitations

This is an educational prototype, not a production-ready workforce monitoring or project-management system.

- The timer accumulates elapsed time in the task record. Individual work-session history is not currently persisted, although a `work_session` table is defined in the schema.
- The ranking period selector is present in the interface, but the current query aggregates all tasks rather than filtering by the selected period.
- Passwords are currently hashed with plain SHA-256 without a salt. A dedicated password-hashing algorithm and stronger account setup flow are required before any production use.
- The included local database is intentionally not part of this repository. A fresh database is created when the application starts.

## Repository contents

- `main.py` — application entry point
- `login.py` — authentication window
- `admin_panel.py` / `admin_panel.ui` — administrator interface and logic
- `employee_panel.py` / `employee_panel.ui` — employee interface and logic
- `auth_window.ui` — login layout
- `database.py` — SQLite schema and database operations
- `export_service.py` — text report generation
- `requirements.txt` — Python dependencies

## Author

Anastasia Sukhanova — individual project.
