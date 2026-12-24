from database.queries import execute_query


def get_project_stages(project_id):
    return execute_query("""
        SELECT id, title, is_completed, position
        FROM stages
        WHERE progect_id = %s
        ORDER BY position, id;
    """, (project_id,), fetch="all")


def create_stage(project_id, title, position):
    result = execute_query("""
        INSERT INTO stages (
            progect_id, title, position
        )
        VALUES (%s, %s, %s)
        RETURNING id;
    """, (
        project_id, title, position
    ), fetch="one")

    return result[0]


def update_stage(stage_id, title, position):
    return execute_query("""
        UPDATE stages
        SET title = %s,
            position = %s
        WHERE id = %s;
    """, (title, position, stage_id)) > 0


def set_stage_completed(stage_id, is_completed):
    return execute_query("""
        UPDATE stages
        SET is_completed = %s
        WHERE id = %s;
    """, (is_completed, stage_id)) > 0


def delete_stage(stage_id):
    return execute_query("""
        DELETE FROM stages
        WHERE id = %s;
    """, (stage_id,)) > 0


def get_project_progress(project_id):
    result = execute_query("""
        SELECT COUNT(*),
               COUNT(*) FILTER (
                   WHERE is_completed = TRUE
               )
        FROM stages
        WHERE progect_id = %s;
    """, (project_id,), fetch="one")

    total, completed = result

    if total == 0:
        return 0

    return round(completed / total * 100, 1)

