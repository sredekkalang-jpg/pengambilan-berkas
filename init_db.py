import sqlite3
import bcrypt

conn = sqlite3.connect("users.db")
cur = conn.cursor()

# tabel user
cur.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# tabel scan
cur.execute("""
CREATE TABLE IF NOT EXISTS scans(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT,
    nim TEXT,
    prodi TEXT,
    pelayanan TEXT,
    petugas TEXT,
    status TEXT,
    waktu TEXT
)
""")

# admin default
username = "admin"
password = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt()).decode()

try:
    cur.execute(
        "INSERT INTO users(username,password) VALUES(?,?)",
        (username,password)
    )
except:
    pass

conn.commit()
conn.close()

print("Database berhasil dibuat")