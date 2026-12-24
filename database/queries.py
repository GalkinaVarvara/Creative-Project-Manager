from database.connection import get_connection


def execute_query(query, params=(), fetch=None):
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute(query, params)

            if fetch == "all":
                result = cur.fetchall()

            elif fetch == "one":
                result = cur.fetchone()

            else:
                result = cur.rowcount

        conn.commit()
        return result

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
