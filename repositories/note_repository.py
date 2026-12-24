from database.queries import execute_query


def get_project_notes(project_id):
    return execute_query("""
        SELECT id, content, created_at
        FROM notes
        WHERE project_id = %s
        ORDER BY created_at DESC, id DESC;
    """, (project_id,), fetch="all")


def create_note(project_id, content):
    result = execute_query("""
        INSERT INTO notes (
            project_id, content
        )
        VALUES (%s, %s)
        RETURNING id;
    """, (project_id, content), fetch="one")

    return result[0]


def update_note(note_id, content):
    return execute_query("""
        UPDATE notes
        SET content = %s
        WHERE id = %s;
    """, (content, note_id)) > 0


def delete_note(note_id):
    return execute_query("""
        DELETE FROM notes
        WHERE id = %s;
    """, (note_id,)) > 0
