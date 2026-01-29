import json
import pyodbc
import os
from dotenv import load_dotenv

load_dotenv()


def connect_to_db():

    server = os.getenv('MS_SQL_SERVER')
    database = os.getenv('MS_SQL_DATABASE')
    user = os.getenv('MS_SQL_USER')
    password = os.getenv('MS_SQL_KEY')

    connection_string = (
        f"DRIVER={{ODBC Driver 18 for SQL Server}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"UID={user};"
        f"PWD={password};"
        f"TrustServerCertificate=yes;"  # Для локальных баз данных без проверки сертификата
    )

    try:
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        return conn, cursor
    except pyodbc.Error as pe:
        print(f"Ошибка подключения: {pe}")
        raise


def execute_query(cursor, query):
    """Выполняет SQL запрос и возвращает результаты"""
    try:
        cursor.execute(query)
        rows = cursor.fetchall()

        # Получаем названия колонок
        columns = [column[0] for column in cursor.description]

        # Преобразуем в список словарей для удобства
        results = []
        for row in rows:
            result_dict = {}
            for i, column in enumerate(columns):
                result_dict[column] = row[i]
            results.append(result_dict)

        return results
    except pyodbc.Error as e:
        print(f"Ошибка выполнения запроса: {e}")
        print(f"Запрос: {query}")
        return []


def main():
    try:
        # Подключаемся к базе данных
        conn, cursor = connect_to_db()
        print("Подключение к базе данных успешно установлено")

        # 1. EXISTS
        q1 = execute_query(cursor, """
        SELECT * FROM Departments d 
        WHERE EXISTS (SELECT 1 FROM Donations WHERE DepartmentId = d.id)
        """)

        # 2. EXISTS
        q2 = execute_query(cursor, """
        SELECT * FROM Doctors d 
        WHERE EXISTS (SELECT 1 FROM DoctorsExaminations WHERE DoctorId = d.id)
        """)

        # 3. ANY
        q3 = execute_query(cursor, """
        SELECT * FROM Doctors 
        WHERE Salary > ANY (SELECT Salary FROM Doctors WHERE Premium < 10000)
        """)

        # 4. SOME
        q4 = execute_query(cursor, """
        SELECT * FROM Wards 
        WHERE Places = SOME (SELECT Places FROM Wards WHERE DepartmentId = 2)
        """)

        # 5. ALL
        q5 = execute_query(cursor, """
        SELECT * FROM Doctors 
        WHERE Salary > ALL (SELECT Salary FROM Doctors WHERE Premium < 8000)
        """)

        # 6. ANY + ALL
        q6 = execute_query(cursor, """
        SELECT d.Name, w.Places 
        FROM Departments d JOIN Wards w ON d.id = w.DepartmentId
        WHERE w.Places > ALL (SELECT Places FROM Wards WHERE DepartmentId = 1)
          AND w.Places < ANY (SELECT Places FROM Wards WHERE DepartmentId = 3)
        """)

        # 7. UNION
        q7 = execute_query(cursor, """
        SELECT Name FROM Departments WHERE Building = 1
        UNION
        SELECT Name FROM Departments WHERE Building = 2
        """)

        # 8. UNION ALL
        q8 = execute_query(cursor, """
        SELECT Name FROM Departments WHERE Building = 1
        UNION ALL
        SELECT Name FROM Departments WHERE Building = 1
        """)

        # 9. INNER JOIN
        q9 = execute_query(cursor, """
        SELECT d.Name, w.Name as Ward 
        FROM Departments d 
        INNER JOIN Wards w ON d.id = w.DepartmentId
        """)

        # 10. LEFT JOIN
        q10 = execute_query(cursor, """
        SELECT doc.Surname, de.StartTime 
        FROM Doctors doc 
        LEFT JOIN DoctorsExaminations de ON doc.id = de.DoctorId
        """)

        # 11. RIGHT JOIN
        q11 = execute_query(cursor, """
        SELECT de.StartTime, e.Name 
        FROM Examinations e 
        RIGHT JOIN DoctorsExaminations de ON e.id = de.ExaminationId
        """)

        # 12. FULL JOIN
        q12 = execute_query(cursor, """
        SELECT d.Name, dn.Amount 
        FROM Departments d 
        FULL JOIN Donations dn ON d.id = dn.DepartmentId
        """)

        # 13. LEFT + RIGHT JOIN
        q13 = execute_query(cursor, """
        SELECT doc.Name, d.Name as Department 
        FROM Doctors doc
        LEFT JOIN DoctorsExaminations de ON doc.id = de.DoctorId
        LEFT JOIN Wards w ON de.WardId = w.id
        RIGHT JOIN Departments d ON w.DepartmentId = d.id
        """)

        # Сохраняем все результаты
        results = {
            "exists1": q1, "exists2": q2,
            "any": q3, "some": q4, "all": q5,
            "combination": q6, "union": q7, "union_all": q8,
            "inner_join": q9, "left_join": q10, "right_join": q11,
            "full_join": q12, "left_right_join": q13
        }

        with open('simple_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2, default=str)

        print("Готово! Результаты сохранены в simple_results.json")

    except pyodbc.Error as e:
        print(f"Ошибка подключения к базе данных: {e}")
    except Exception as e:
        print(f"Произошла ошибка: {e}")
    finally:
        # Закрываем соединение, если оно было открыто
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()
            print("Соединение с базой данных закрыто")


if __name__ == "__main__":
    main()