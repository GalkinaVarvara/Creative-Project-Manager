from database.connection import get_connection




def main():
    conn = get_connection()
    cur = conn.cursor()


    cur.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        ORDER BY table_name;
    """)


    tables = cur.fetchall()


    print("Подключение успешно!")
    print("Таблицы базы данных:")


    for table in tables:
        print("-", table[0])


    cur.close()
    conn.close()




if __name__ == "__main__":
    main()


