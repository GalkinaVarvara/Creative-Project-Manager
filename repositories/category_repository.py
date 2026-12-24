from database.queries import execute_query


def get_all_categories():
    return execute_query("""
        SELECT id, name
        FROM categories
        ORDER BY name;
    """, fetch="all")


def get_category_by_id(category_id):
    return execute_query("""
        SELECT id, name
        FROM categories
        WHERE id = %s;
    """, (category_id,), fetch="one")
