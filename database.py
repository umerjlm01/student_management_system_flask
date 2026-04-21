import psycopg2

class DatabaseManager:
    def __init__(self):
        try:
            self.conn = psycopg2.connect(
                database="students_crud",
                user="postgres",
                password="12345",
                host="localhost",
                port="5432"
            )
            self.cur = self.conn.cursor()
            print("Database Created Sucessfully!")
        except Exception as e:
            print("Database was not created!")

    def create_table(self):
        try:
            self.cur.execute("""
            CREATE TABLE IF NOT EXISTS students (
                sapid INT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                age INT NOT NULL,
                department VARCHAR(100),
                grade VARCHAR(5),
                semester VARCHAR(20),
                qr_code TEXT,
                created_at TIMESTAMP DEFAULT NOW() 
            );
        """)
            self.conn.commit()
            print("Students Table Created Sucessfully")
        

        except Exception as e:
            print("Student tables not created!", e)

    def create_table_users(self):
        try:
            self.cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                name VARCHAR(60),
                email VARCHAR(60) UNIQUE,
                password_hash TEXT,
                role VARCHAR(20),
                created_at TIMESTAMP DEFAULT NOW()
                );
            """)
            self.conn.commit()
            print("User Table Created Sucessfully")

        except Exception as e:
            print("Could not create table users", e)

    def add_user_db(self, name, email, hash_password, role ):
        try:
            self.cur.execute("SELECT * FROM users WHERE email = %s", (email,))
            if self.cur.fetchone():
                return False
            
            self.cur.execute("INSERT INTO users (name, email, password_hash, role) VALUES (%s, %s, %s, %s)",
            (name, email, hash_password, role))
            self.conn.commit()
        except Exception as e:
            print("Could not add a user", e)

    def get_user_db(self, email):
        try:
            self.cur.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = self.cur.fetchone()
            return user
        except Exception as e:
            print("Email was not found in the database!", e)
            return None


    def add_student_db(self, sapid, name, age, department, grade, semester):
        try:
                self.cur.execute("SELECT * FROM students WHERE sapid = %s", (sapid,))
                if self.cur.fetchone():
                    return False 
                self.cur.execute("""
                    INSERT INTO students (sapid, name, age, department, grade, semester)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """,(sapid, name, age, department, grade, semester))
                self.conn.commit()
                print("Student Data Inserted!")
                return True
        except Exception as e:
            print("Data not inserted!", e)
            return False

    def get_qr_code(self, sapid, qr_base64):
        try:
            self.cur.execute("UPDATE students SET qr_code=%s WHERE sapid=%s", (qr_base64, sapid))
            self.conn.commit()
            print("QR Code Updated!")
        except Exception as e:
            print("Could not update QR code:", e)

    def view_student_db(self):
        try:
            self.cur.execute("SELECT * FROM students")
            return self.cur.fetchall()
        except Exception as e:
            print("Could Not view students")

    def search_student_db(self, sapid):
        try:
            self.cur.execute("SELECT * FROM students WHERE sapid=%s", (sapid,))
            result = self.cur.fetchone()
            return result

        except Exception as e:
            print("Could not search student", e)
            return None

    def delete_student_db(self, sapid):
        try:
            self.cur.execute("DELETE FROM students WHERE sapid=%s", (sapid,))
            self.conn.commit()
            print("Deleted!")
        except Exception as e:
            print("Could not delete!")

    def edit_student_db(self, sapid, name, age, department, grade, semester):
        try:
            self.cur.execute("""
        UPDATE students
        SET name=%s, age=%s, department=%s, grade=%s, semester=%s
        WHERE sapid=%s
    """, (name, age, department, grade, semester, sapid))
            self.conn.commit()
        except Exception as e:
            print("Could not edit", e)

    def search_student_department(self, department):
         try:
            self.cur.execute("SELECT * FROM students WHERE department ILIKE %s", ('%' + department + '%',))
            result = self.cur.fetchall()
            return result
         except Exception as e:
            print("Could not fetch:", e)
            return None
    






