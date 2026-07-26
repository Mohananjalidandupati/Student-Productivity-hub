import sqlite3

DATABASE = "database.db"

conn = sqlite3.connect(DATABASE)
cursor = conn.cursor()

# ---------------- USERS TABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    branch TEXT,
    year TEXT,
    roll_no TEXT,
    phone TEXT
)
""")

# ---------------- TASKS TABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    priority TEXT DEFAULT 'Medium',
    status TEXT DEFAULT 'Pending',
    due_date TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)
)
""")

# ---------------- STUDY MATERIALS ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS study_materials(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    title TEXT NOT NULL,
    resource TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)
)
""")

# ---------------- STUDY TRACKER ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS study_tracker(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    hours REAL NOT NULL,
    study_date TEXT NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id)
)
""")

# ---------------- ASSIGNMENTS ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS assignments(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    title TEXT NOT NULL,
    due_date TEXT NOT NULL,
    status TEXT DEFAULT 'Pending',
    FOREIGN KEY(user_id) REFERENCES users(id)
)
""")

# ---------------- ATTENDANCE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    total_classes INTEGER NOT NULL,
    attended_classes INTEGER NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id)
)
""")

# ---------------- TIMETABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS timetable(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    subject TEXT NOT NULL,
    time TEXT NOT NULL,
    faculty TEXT,
    room TEXT,
    FOREIGN KEY(user_id) REFERENCES users(id)
)
""")

conn.commit()

# Add new profile columns for existing databases
try:
    cursor.execute("ALTER TABLE users ADD COLUMN branch TEXT")
except:
    pass

try:
    cursor.execute("ALTER TABLE users ADD COLUMN year TEXT")
except:
    pass

try:
    cursor.execute("ALTER TABLE users ADD COLUMN roll_no TEXT")
except:
    pass

try:
    cursor.execute("ALTER TABLE users ADD COLUMN phone TEXT")
except:
    pass

conn.commit()
conn.close()

print("Database updated successfully.")