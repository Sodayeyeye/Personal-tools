"""
数据库模块 - 使用 SQLite 存储任务数据
"""
import sqlite3
import os
from datetime import datetime, date

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'notebook.db')

def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """初始化数据库表"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # 任务表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            target_date DATE NOT NULL,
            completed INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            completed_at DATETIME
        )
    ''')
    
    # 设置表（用于保存皮肤等配置）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def add_task(title, description, target_date):
    """添加新任务"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO tasks (title, description, target_date) VALUES (?, ?, ?)',
        (title, description, target_date)
    )
    conn.commit()
    task_id = cursor.lastrowid
    conn.close()
    return task_id

def get_tasks_by_date(target_date):
    """获取指定日期的任务"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'SELECT * FROM tasks WHERE target_date = ? ORDER BY completed, created_at',
        (target_date,)
    )
    tasks = cursor.fetchall()
    conn.close()
    return tasks

def get_all_task_dates():
    """获取所有有任务的日期"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT target_date FROM tasks ORDER BY target_date DESC')
    dates = [row['target_date'] for row in cursor.fetchall()]
    conn.close()
    return dates

def update_task_status(task_id, completed):
    """更新任务完成状态"""
    conn = get_connection()
    cursor = conn.cursor()
    completed_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S') if completed else None
    cursor.execute(
        'UPDATE tasks SET completed = ?, completed_at = ? WHERE id = ?',
        (1 if completed else 0, completed_at, task_id)
    )
    conn.commit()
    conn.close()

def delete_task(task_id):
    """删除任务"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()

def update_task(task_id, title, description):
    """更新任务内容"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'UPDATE tasks SET title = ?, description = ? WHERE id = ?',
        (title, description, task_id)
    )
    conn.commit()
    conn.close()

def get_setting(key, default=None):
    """获取设置项"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT value FROM settings WHERE key = ?', (key,))
    row = cursor.fetchone()
    conn.close()
    return row['value'] if row else default

def set_setting(key, value):
    """保存设置项"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)',
        (key, value)
    )
    conn.commit()
    conn.close()

def get_tasks_count_by_month(year, month):
    """获取某月每天的任务数量"""
    conn = get_connection()
    cursor = conn.cursor()
    start_date = f"{year}-{month:02d}-01"
    if month == 12:
        end_date = f"{year+1}-01-01"
    else:
        end_date = f"{year}-{month+1:02d}-01"
    
    cursor.execute('''
        SELECT target_date, COUNT(*) as count 
        FROM tasks 
        WHERE target_date >= ? AND target_date < ?
        GROUP BY target_date
    ''', (start_date, end_date))
    
    result = {row['target_date']: row['count'] for row in cursor.fetchall()}
    conn.close()
    return result
