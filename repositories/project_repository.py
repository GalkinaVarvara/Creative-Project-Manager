from database.connection import get_connection




def get_all_projects():
    conn = get_connection()


    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, title, category_id,
                       description, status, start_date,
                       deadline, created_at
                FROM projects
                ORDER BY id;
            """)


            return cur.fetchall()


    finally:
        conn.close()




def get_project_by_id(project_id):
    conn = get_connection()


    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, title, category_id,
                       description, status, start_date,
                       deadline, created_at
                FROM projects
                WHERE id = %s;
            """, (project_id,))


            return cur.fetchone()


    finally:
        conn.close()




def create_project(project_id, title, category_id,
                   status, description=None,
                   start_date=None, deadline=None):


    conn = get_connection()


    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO projects (
                    id, title, category_id,
                    description, status, start_date,
                    deadline, created_at
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP
                )
                RETURNING id;
            """, (
                project_id, title, category_id,
                description, status, start_date,
                deadline
            ))


            new_id = cur.fetchone()[0]


        conn.commit()
        return new_id


    except Exception:
        conn.rollback()
        raise


    finally:
        conn.close()




def update_project(project_id, title, category_id,
                   status, description=None,
                   start_date=None, deadline=None):


    conn = get_connection()


    try:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE projects
                SET title = %s,
                    category_id = %s,
                    description = %s,
                    status = %s,
                    start_date = %s,
                    deadline = %s
                WHERE id = %s;
            """, (
                title, category_id, description,
                status, start_date, deadline,
                project_id
            ))


            updated = cur.rowcount > 0


        conn.commit()
        return updated


    except Exception:
        conn.rollback()
        raise


    finally:
        conn.close()




def delete_project(project_id):
    conn = get_connection()


    try:
        with conn.cursor() as cur:
            cur.execute("""
                DELETE FROM projects
                WHERE id = %s;
            """, (project_id,))


            deleted = cur.rowcount > 0


        conn.commit()
        return deleted


    except Exception:
        conn.rollback()
        raise


    finally:
        conn.close()
