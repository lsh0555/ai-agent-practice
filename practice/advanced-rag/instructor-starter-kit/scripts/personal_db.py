import os

import psycopg
from dotenv import load_dotenv


def get_connection():
    load_dotenv(dotenv_path=".env")

    expected_user = os.environ["DB_USER"].split(".")[0]
    expected_schema = os.environ["DB_SCHEMA"]

    if expected_schema in ("public", "extensions", "information_schema"):
        raise RuntimeError("Personal schema required")

    conn = psycopg.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        sslmode=os.environ["DB_SSLMODE"],
        connect_timeout=10
    )

    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, current_schema()"
            )

            db_user, db_schema = cur.fetchone()

            if db_user != expected_user:
                raise RuntimeError("DB account mismatch")

            if db_schema != expected_schema:
                raise RuntimeError("DB schema mismatch")

        return conn

    except Exception:
        conn.close()
        raise




def upsert_chunks(rows):
    from psycopg import sql
    import json

    schema = os.environ["DB_SCHEMA"]

    query = sql.SQL("""
        INSERT INTO {}.poc_chunks
            (id, source, page, content, embedding)
        VALUES (%s, %s, %s, %s, %s::extensions.vector)
        ON CONFLICT (id) DO UPDATE SET
            source = EXCLUDED.source,
            page = EXCLUDED.page,
            content = EXCLUDED.content,
            embedding = EXCLUDED.embedding
    """).format(sql.Identifier(schema))

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(
                query,
                [
                    (
                        row["id"],
                        row["source"],
                        row["page"],
                        row["content"],
                        json.dumps(row["embedding"])
                    )
                    for row in rows
                ]
            )