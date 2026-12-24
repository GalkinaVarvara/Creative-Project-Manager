from database.queries import execute_query


def get_all_materials():
    return execute_query("""
        SELECT id, name, unit
        FROM materials
        ORDER BY name;
    """, fetch="all")


def create_material(name, unit):
    result = execute_query("""
        INSERT INTO materials (name, unit)
        VALUES (%s, %s)
        RETURNING id;
    """, (name, unit), fetch="one")

    return result[0]


def update_material(material_id, name, unit):
    return execute_query("""
        UPDATE materials
        SET name = %s, unit = %s
        WHERE id = %s;
    """, (name, unit, material_id)) > 0


def delete_material(material_id):
    return execute_query("""
        DELETE FROM materials
        WHERE id = %s;
    """, (material_id,)) > 0


def get_project_materials(project_id):
    return execute_query("""
        SELECT m.id, m.name, m.unit,
               pm.quantity, pm.unit_price,
               pm.quantity * pm.unit_price AS total
        FROM project_materials AS pm
        JOIN materials AS m
            ON pm.material_id = m.id
        WHERE pm.progect_id = %s
        ORDER BY m.name;
    """, (project_id,), fetch="all")


def add_material_to_project(project_id, material_id,
                            quantity, unit_price):

    execute_query("""
        INSERT INTO project_materials (
            progect_id, material_id,
            quantity, unit_price
        )
        VALUES (%s, %s, %s, %s);
    """, (
        project_id, material_id,
        quantity, unit_price
    ))


def update_project_material(project_id, material_id,
                            quantity, unit_price):

    return execute_query("""
        UPDATE project_materials
        SET quantity = %s,
            unit_price = %s
        WHERE progect_id = %s
          AND material_id = %s;
    """, (
        quantity, unit_price,
        project_id, material_id
    )) > 0


def remove_material_from_project(project_id, material_id):
    return execute_query("""
        DELETE FROM project_materials
        WHERE progect_id = %s
          AND material_id = %s;
    """, (project_id, material_id)) > 0


def get_project_cost(project_id):
    result = execute_query("""
        SELECT COALESCE(
            SUM(quantity * unit_price), 0
        )
        FROM project_materials
        WHERE progect_id = %s;
    """, (project_id,), fetch="one")

    return result[0]
