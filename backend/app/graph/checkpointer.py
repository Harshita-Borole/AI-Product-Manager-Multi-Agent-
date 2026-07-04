import sqlite3

from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver

from app.config import Config


def build_checkpointer():
    if Config.NO_DB:
        return MemorySaver()
    conn = sqlite3.connect(Config.SQLITE_PATH, check_same_thread=False)
    return SqliteSaver(conn)
