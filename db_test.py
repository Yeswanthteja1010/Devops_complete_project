from database import get_db_connection


def test_database_connection():
    conn = get_db_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database(), current_user;")
            result = cur.fetchone()

        assert result[0] == "taskmanager_test"
        assert result[1] == "taskuser"

    finally:
        conn.close()
