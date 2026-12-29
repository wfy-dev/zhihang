from __future__ import annotations

import os

from psycopg import Connection, connect
from psycopg.rows import dict_row


def get_db_connection() -> Connection:
    host = os.getenv("DB_HOST", "127.0.0.1").strip() or "127.0.0.1"
    port = int(os.getenv("DB_PORT", "5432").strip() or "5432")
    db_name = os.getenv("DB_NAME", "zhihang").strip() or "zhihang"
    default_db_user = os.getenv("USER", "zhihang")
    db_user = os.getenv("DB_USER", default_db_user).strip() or default_db_user
    db_password = os.getenv("DB_PASSWORD", "")
    db_sslmode = os.getenv("DB_SSLMODE", "prefer").strip() or "prefer"

    connect_kwargs: dict[str, object] = {
        "host": host,
        "port": port,
        "dbname": db_name,
        "user": db_user,
        "sslmode": db_sslmode,
        "row_factory": dict_row,
    }
    if db_password:
        connect_kwargs["password"] = db_password

    return connect(**connect_kwargs)
