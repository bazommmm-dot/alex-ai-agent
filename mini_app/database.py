import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "wb_bidder.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY,
            name TEXT DEFAULT '',
            api_key TEXT DEFAULT '',
            status TEXT DEFAULT 'empty'
        )
        """
    )
    for i in range(1, 6):
        cur.execute(
            "INSERT OR IGNORE INTO accounts (id, name, api_key, status) VALUES (?, '', '', 'empty')",
            (i,),
        )
    conn.commit()
    conn.close()


def get_accounts():
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT id, name, api_key, status FROM accounts ORDER BY id")
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows


def get_account(account_id: int):
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT id, name, api_key, status FROM accounts WHERE id = ?", (account_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def save_account(account_id: int, name: str, api_key: str, status: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE accounts SET name = ?, api_key = ?, status = ? WHERE id = ?",
        (name, api_key, status, account_id),
    )
    conn.commit()
    conn.close()
