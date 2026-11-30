import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data" / "catalogue.db"
SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    topic TEXT NOT NULL
)
"""


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DB_PATH, autocommit=False)) as con:
        with con:
            con.execute(SCHEMA)


def list_items(topic=None):
    with closing(sqlite3.connect(DB_PATH, autocommit=False)) as con:
        if topic is not None:
            cur = con.execute(
                "SELECT id, title, topic FROM items WHERE topic = ? ORDER BY id",
                (topic,),
            )
        else:
            cur = con.execute("SELECT id, title, topic FROM items ORDER BY id")
        rows = cur.fetchall()
    return [{"id": row[0], "title": row[1], "topic": row[2]} for row in rows]


def add_item(title, topic):
    with closing(sqlite3.connect(DB_PATH, autocommit=False)) as con:
        with con:
            cur = con.execute(
                "INSERT INTO items (title, topic) VALUES (?, ?)",
                (title, topic),
            )
            item_id = cur.lastrowid
    return {"id": item_id, "title": title, "topic": topic}


def update_item(item_id, title, topic):
    with closing(sqlite3.connect(DB_PATH, autocommit=False)) as con:
        with con:
            cur = con.execute(
                "UPDATE items SET title = ?, topic = ? WHERE id = ?",
                (title, topic, item_id),
            )
            updated = cur.rowcount
    if updated == 0:
        return None
    return {"id": item_id, "title": title, "topic": topic}
