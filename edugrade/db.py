import sqlite3

class Database:
    _instance = None

    def __new__(cls, db_name="edugrade.db"):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance.conn = sqlite3.connect(db_name)
            cls._instance.conn.row_factory = sqlite3.Row
            cls._instance._init_db()
        return cls._instance

    def _init_db(self):
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                dept TEXT DEFAULT 'CSE'
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS marks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                course_code TEXT,
                total_marks REAL,
                grade TEXT,
                grade_point REAL,
                FOREIGN KEY (student_id) REFERENCES students(id)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                credit REAL NOT NULL
            )
        """)
        self.conn.commit()

    def get_connection(self):
        return self.conn
