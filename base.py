import sqlite3
from datetime import datetime

DB_NAME = "database.db"


# DB yaratish
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Users jadvali
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_name TEXT,
            is_blocked INTEGER DEFAULT 0
        )
    """)

    # Movies jadvali
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT,
            language TEXT,
            image TEXT,
            file TEXT,
            created_at TEXT
        )
    """)

    # Channels jadvali
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS blocked_users (
    user_id INTEGER PRIMARY KEY,
    blocked_at TEXT
    )
    """)

    conn.commit()
    conn.close()




# USERS
def add_user(user_id: int, username: str, first_name: str, last_name: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (user_id, username, first_name, last_name, is_blocked)
        VALUES (?, ?, ?, ?, 0)
        ON CONFLICT(user_id) DO UPDATE SET 
            username=excluded.username,
            first_name=excluded.first_name,
            last_name=excluded.last_name
    """, (user_id, username, first_name, last_name))
    conn.commit()
    conn.close()


def block_user(user_id: int):
    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    cur.execute("UPDATE users SET is_blocked=1 WHERE user_id=?", (user_id,))
    con.commit()
    con.close()

def unblock_user(user_id: int):
    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    cur.execute("UPDATE users SET is_blocked=0 WHERE user_id=?", (user_id,))
    con.commit()
    con.close()



def get_all_users():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users")
    users = [row[0] for row in cursor.fetchall()]
    conn.close()
    return users


# MOVIES
def add_movie(title, description, language, image=None, file=None):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO movies (title, description, language, image, file, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, description, language, image, file, datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()


def get_movie(movie_id: int):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, title, description, language, image, file, created_at
        FROM movies WHERE id=?
    """, (movie_id,))
    movie = cursor.fetchone()
    conn.close()
    return movie

# ================= Kino o‘chirish ================= #
def remove_movie(movie_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM movies WHERE id=?", (movie_id,))
    if cursor.fetchone() is None:
        conn.close()
        return False
    cursor.execute("DELETE FROM movies WHERE id=?", (movie_id,))
    conn.commit()
    conn.close()
    return True

# ================= Kino tahrirlash ================= #
def update_movie(movie_id: int, title=None, description=None, language=None, image=None, file=None):
    movie = get_movie(movie_id)
    if not movie:
        return False

    # Agar qiymat kiritilgan bo‘lsa, yangilaymiz
    new_title = title if title is not None else movie[1]
    new_description = description if description is not None else movie[2]
    new_language = language if language is not None else movie[3]
    new_image = image if image is not None else movie[4]
    new_file = file if file is not None else movie[5]

    # DB update query
    con = sqlite3.connect("database.db")
    cur = con.cursor()
    cur.execute("""
        UPDATE movies
        SET title=?, description=?, language=?, image=?, file=?
        WHERE id=?
    """, (new_title, new_description, new_language, new_image, new_file, movie_id))
    con.commit()
    con.close()
    return True


# CHANNELS
def add_channel(channel_id: str, invite_link: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO channels (channel_id, invite_link)
        VALUES (?, ?)
        ON CONFLICT(channel_id) DO UPDATE SET invite_link=excluded.invite_link
    """, (channel_id, invite_link))
    conn.commit()
    conn.close()


def remove_channel(channel_id: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM channels WHERE channel_id=?", (channel_id,))
    conn.commit()
    conn.close()


def get_channels():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT channel_id, invite_link FROM channels")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_all_movies():
    con = sqlite3.connect("database.db")
    cur = con.cursor()
    cur.execute("SELECT id, title FROM movies")
    movies = cur.fetchall()
    con.close()
    return movies


# STATISTICS
def get_stats():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE is_blocked=1")
    blocked_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM movies")
    total_movies = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM channels")
    total_channels = cursor.fetchone()[0]

    conn.close()

    return {
        "total_users": total_users,
        "blocked_users": blocked_users,
        "total_movies": total_movies,
        "total_channels": total_channels
    }


# Run paytida DB yaratish
if __name__ == "__main__":
    init_db()
    print("Database yaratildi va jadvallar tayyor!")
