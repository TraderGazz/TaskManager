# database.py
import sqlite3
from datetime import datetime
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "tasks.db")
print("Используемая база данных:", DB_NAME)



def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # Основные задачи
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'active',
            created_at TEXT,
            updated_at TEXT
        )
    """)

    # Архив задач
    cur.execute("""
        CREATE TABLE IF NOT EXISTS archive (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TEXT,
            completed_at TEXT
        )
    """)

    conn.commit()
    conn.close()


# ---------- CRUD по задачам ----------

def add_task(title, description):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    cur.execute("""
        INSERT INTO tasks (title, description, status, created_at, updated_at)
        VALUES (?, ?, 'active', ?, ?)
    """, (title, description, now, now))

    conn.commit()
    conn.close()


def get_tasks():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, status, created_at FROM tasks ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def update_status(task_id, new_status):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    now = datetime.now().strftime("%d.%m.%Y %H:%M")

    cur.execute("""
        UPDATE tasks SET status=?, updated_at=? WHERE id=?
    """, (new_status, now, task_id))

    conn.commit()
    conn.close()


def delete_task(task_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()
    conn.close()


# ---------- Архив ----------

def move_done_to_archive():
    """Переносит все задачи со статусом 'done' в архив."""
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT id, title, created_at, updated_at FROM tasks WHERE status='done'")
    done_tasks = cur.fetchall()

    for task_id, title, created_at, completed_at in done_tasks:
        cur.execute("""
            INSERT INTO archive (title, created_at, completed_at)
            VALUES (?, ?, ?)
        """, (title, created_at, completed_at))
        cur.execute("DELETE FROM tasks WHERE id=?", (task_id,))

    conn.commit()
    conn.close()


def get_archive():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT id, title, created_at, completed_at FROM archive ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_archive_item(item_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM archive WHERE id=?", (item_id,))
    conn.commit()
    conn.close()


def clear_archive():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM archive")
    conn.commit()
    conn.close()
