from database.queries import execute_query


def get_all_projects():
    return execute_query("""
        SELECT id, title, category_id,
               description, status, start_date,
               deadline, created_at
        FROM projects
        ORDER BY id;
    """, fetch="all")


def get_project_by_id(project_id):
    return execute_query("""
        SELECT id, title, category_id,
               description, status, start_date,
               deadline, created_at
        FROM projects
        WHERE id = %s;
    """, (project_id,), fetch="one")


def create_project(title, category_id, status,
                   description=None, start_date=None,
                   deadline=None):

    result = execute_query("""
        INSERT INTO projects (
            title, category_id, status,
            description, start_date, deadline
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id;
    """, (
        title, category_id, status,
        description, start_date, deadline
    ), fetch="one")

    return result[0]


def update_project(project_id, title, category_id,
                   status, description=None,
                   start_date=None, deadline=None):

    return execute_query("""
        UPDATE projects
        SET title = %s,
            category_id = %s,
            status = %s,
            description = %s,
            start_date = %s,
            deadline = %s
        WHERE id = %s;
    """, (
        title, category_id, status,
        description, start_date, deadline,
        project_id
    )) > 0


def delete_project(project_id):
    return execute_query("""
        DELETE FROM projects
        WHERE id = %s;
    """, (project_id,)) > 0
