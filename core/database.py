import sqlite3
from pathlib import Path
from typing import Optional, List, Dict, Any

DB_PATH = Path(__file__).resolve().parent.parent / "wb_bidder.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY,
            name TEXT DEFAULT '',
            api_key TEXT DEFAULT '',
            status TEXT DEFAULT 'empty'
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS bidder_rules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER NOT NULL,
            advert_id INTEGER NOT NULL,
            nm_id INTEGER NOT NULL,
            placement TEXT DEFAULT 'combined',
            target_position INTEGER DEFAULT 5,
            min_bid_kopecks INTEGER DEFAULT 100,
            max_bid_kopecks INTEGER DEFAULT 1000,
            step_kopecks INTEGER DEFAULT 50,
            enabled INTEGER DEFAULT 0,
            last_status TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS bid_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER,
            advert_id INTEGER,
            nm_id INTEGER,
            placement TEXT,
            old_bid_kopecks INTEGER,
            new_bid_kopecks INTEGER,
            result TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    for i in range(1, 6):
        cur.execute(
            "INSERT OR IGNORE INTO accounts (id, name, api_key, status) VALUES (?, '', '', 'empty')",
            (i,),
        )

    conn.commit()
    conn.close()


def get_accounts() -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute("SELECT id, name, api_key, status FROM accounts ORDER BY id").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_account(account_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    row = conn.execute(
        "SELECT id, name, api_key, status FROM accounts WHERE id = ?",
        (account_id,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def save_account(account_id: int, name: str, api_key: str, status: str):
    conn = get_connection()
    conn.execute(
        "UPDATE accounts SET name = ?, api_key = ?, status = ? WHERE id = ?",
        (name.strip(), api_key.strip(), status, account_id),
    )
    conn.commit()
    conn.close()


def create_rule(account_id: int, advert_id: int, nm_id: int, placement: str, target_position: int,
                min_bid_kopecks: int, max_bid_kopecks: int, step_kopecks: int):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO bidder_rules
        (account_id, advert_id, nm_id, placement, target_position, min_bid_kopecks, max_bid_kopecks, step_kopecks, enabled)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)
        """,
        (account_id, advert_id, nm_id, placement, target_position, min_bid_kopecks, max_bid_kopecks, step_kopecks),
    )
    conn.commit()
    conn.close()


def get_rules() -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute("""
        SELECT r.*, a.name AS account_name, a.api_key AS api_key, a.status AS account_status
        FROM bidder_rules r
        JOIN accounts a ON a.id = r.account_id
        ORDER BY r.id DESC
    """).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_rule(rule_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM bidder_rules WHERE id = ?", (rule_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def set_rule_enabled(rule_id: int, enabled: bool):
    conn = get_connection()
    conn.execute("UPDATE bidder_rules SET enabled = ? WHERE id = ?", (1 if enabled else 0, rule_id))
    conn.commit()
    conn.close()


def delete_rule(rule_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM bidder_rules WHERE id = ?", (rule_id,))
    conn.commit()
    conn.close()


def update_rule_status(rule_id: int, status: str):
    conn = get_connection()
    conn.execute("UPDATE bidder_rules SET last_status = ? WHERE id = ?", (status, rule_id))
    conn.commit()
    conn.close()


def add_bid_log(account_id, advert_id, nm_id, placement, old_bid, new_bid, result):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO bid_logs
        (account_id, advert_id, nm_id, placement, old_bid_kopecks, new_bid_kopecks, result)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (account_id, advert_id, nm_id, placement, old_bid, new_bid, result),
    )
    conn.commit()
    conn.close()


def get_logs(limit: int = 50) -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM bid_logs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]
