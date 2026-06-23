from contextlib import contextmanager
from typing import Generator

import mysql.connector
from mysql.connector import MySQLConnection
from mysql.connector.cursor import MySQLCursorDict

from config import DB_CONFIG


def get_connection() -> MySQLConnection:
    return mysql.connector.connect(**DB_CONFIG)


@contextmanager
def get_cursor(commit: bool = False) -> Generator[MySQLCursorDict, None, None]:
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        yield cursor
        if commit:
            connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()
