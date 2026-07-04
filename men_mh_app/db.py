import sqlite3
import hashlib
import secrets
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).parent / "data.db"


def init_db():
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        # users table
        c.execute(
            '''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE,
                password_hash TEXT,
                salt TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            '''
        )

        # entries table (user-scoped)
        c.execute(
            '''
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER,
                type TEXT,
                mood INTEGER,
                anxiety INTEGER,
                stress INTEGER,
                energy INTEGER,
                sleep_quality INTEGER,
                text TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
            '''
        )

        # goals table
        c.execute(
            '''
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                title TEXT,
                notes TEXT,
                completed INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
            '''
        )

        # user settings (key/value) - e.g., ai_analysis opt-in
        c.execute(
            '''
            CREATE TABLE IF NOT EXISTS user_settings (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                key TEXT,
                value TEXT,
                UNIQUE(user_id, key),
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
            '''
        )

        # user uploaded memes
        c.execute(
            '''
            CREATE TABLE IF NOT EXISTS user_memes (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                text TEXT,
                image_path TEXT,
                tags TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
            '''
        )

        conn.commit()
        # ensure older DBs have new columns
        c.execute("PRAGMA table_info(entries)")
        cols = [r[1] for r in c.fetchall()]
        extras = {
            'anxiety': 'INTEGER',
            'stress': 'INTEGER',
            'energy': 'INTEGER',
            'sleep_quality': 'INTEGER',
        }
        for col, typ in extras.items():
            if col not in cols:
                try:
                    c.execute(f'ALTER TABLE entries ADD COLUMN {col} {typ}')
                except Exception:
                    pass
        conn.commit()

        # meme favorites table
        c.execute(
            '''
            CREATE TABLE IF NOT EXISTS meme_favorites (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                meme_id INTEGER,
                meme_kind TEXT DEFAULT 'builtin',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, meme_id),
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
            '''
        )
        conn.commit()


def _hash_password(password: str, salt: bytes) -> str:
    hashed = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return hashed.hex()


def create_user(username: str, password: str):
    salt = secrets.token_bytes(16)
    phash = _hash_password(password, salt)
    salt_hex = salt.hex()
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        try:
            c.execute('INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)', (username, phash, salt_hex))
            conn.commit()
            return c.lastrowid
        except sqlite3.IntegrityError:
            return None


def get_user_by_username(username: str):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        c.execute('SELECT id, username, password_hash, salt, created_at FROM users WHERE username = ?', (username,))
        return c.fetchone()


def authenticate_user(username: str, password: str):
    row = get_user_by_username(username)
    if not row:
        return None
    user_id, usern, pw_hash, salt_hex, created = row
    salt = bytes.fromhex(salt_hex)
    candidate = _hash_password(password, salt)
    if secrets.compare_digest(candidate, pw_hash):
        return {'id': user_id, 'username': usern}
    return None


def insert_entry(entry_type, mood=None, text=None, user_id=None, anxiety=None, stress=None, energy=None, sleep_quality=None):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        c.execute(
            'INSERT INTO entries (user_id, type, mood, anxiety, stress, energy, sleep_quality, text) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            (user_id, entry_type, mood, anxiety, stress, energy, sleep_quality, text),
        )
        conn.commit()
        return c.lastrowid


def fetch_entries(limit=100, user_id=None):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        cols = 'id, timestamp, type, mood, anxiety, stress, energy, sleep_quality, text'
        if user_id:
            c.execute(f'SELECT {cols} FROM entries WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?', (user_id, limit))
        else:
            c.execute(f'SELECT {cols} FROM entries ORDER BY timestamp DESC LIMIT ?', (limit,))
        return c.fetchall()


def create_goal(user_id, title, notes=None):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        c.execute('INSERT INTO goals (user_id, title, notes, completed) VALUES (?, ?, ?, 0)', (user_id, title, notes))
        conn.commit()
        return c.lastrowid


def fetch_goals(user_id):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        c.execute('SELECT id, title, notes, completed FROM goals WHERE user_id = ? ORDER BY id DESC', (user_id,))
        return c.fetchall()


def complete_goal(goal_id):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        c.execute('UPDATE goals SET completed = 1 WHERE id = ?', (goal_id,))
        conn.commit()


def mood_stats(user_id=None):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        if user_id:
            c.execute("SELECT AVG(mood), MIN(mood), MAX(mood), COUNT(*) FROM entries WHERE user_id = ? AND type = 'mood'", (user_id,))
        else:
            c.execute("SELECT AVG(mood), MIN(mood), MAX(mood), COUNT(*) FROM entries WHERE type = 'mood'")
        row = c.fetchone()
        if row:
            avg, mn, mx, cnt = row
            return {'avg': avg, 'min': mn, 'max': mx, 'count': cnt}
        return {'avg': None, 'min': None, 'max': None, 'count': 0}


def set_user_setting(user_id: int, key: str, value: str):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        try:
            c.execute('INSERT INTO user_settings (user_id, key, value) VALUES (?, ?, ?)', (user_id, key, value))
        except sqlite3.IntegrityError:
            c.execute('UPDATE user_settings SET value = ? WHERE user_id = ? AND key = ?', (value, user_id, key))
        conn.commit()


def get_user_setting(user_id: int, key: str, default=None):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        c.execute('SELECT value FROM user_settings WHERE user_id = ? AND key = ?', (user_id, key))
        row = c.fetchone()
        if row:
            return row[0]
        return default


def fetch_journal_texts(user_id: int, limit=200):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        c.execute('SELECT text, timestamp FROM entries WHERE user_id = ? AND type = ? AND text IS NOT NULL ORDER BY timestamp DESC LIMIT ?', (user_id, 'journal', limit))
        return c.fetchall()


def add_meme_favorite(user_id: int, meme_id: int, meme_kind: str = 'builtin'):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        try:
            c.execute('INSERT INTO meme_favorites (user_id, meme_id, meme_kind) VALUES (?, ?, ?)', (user_id, meme_id, meme_kind))
            conn.commit()
            return c.lastrowid
        except sqlite3.IntegrityError:
            return None


def fetch_meme_favorites(user_id: int):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        c.execute('SELECT meme_id, meme_kind, created_at FROM meme_favorites WHERE user_id = ? ORDER BY created_at DESC', (user_id,))
        return c.fetchall()


def remove_meme_favorite(user_id: int, meme_id: int):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        c.execute('DELETE FROM meme_favorites WHERE user_id = ? AND meme_id = ?', (user_id, meme_id))
        conn.commit()


def add_user_meme(user_id: int, text: str, image_path: str = None, tags: str = None):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        c.execute('INSERT INTO user_memes (user_id, text, image_path, tags) VALUES (?, ?, ?, ?)', (user_id, text, image_path, tags))
        conn.commit()
        return c.lastrowid


def fetch_user_memes(user_id: int = None, limit=200):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        if user_id:
            c.execute('SELECT id, user_id, text, image_path, tags, created_at FROM user_memes WHERE user_id = ? ORDER BY created_at DESC LIMIT ?', (user_id, limit))
        else:
            c.execute('SELECT id, user_id, text, image_path, tags, created_at FROM user_memes ORDER BY created_at DESC LIMIT ?', (limit,))
        return c.fetchall()


def delete_user_meme(user_meme_id: int, user_id: int = None):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        if user_id:
            c.execute('DELETE FROM user_memes WHERE id = ? AND user_id = ?', (user_meme_id, user_id))
        else:
            c.execute('DELETE FROM user_memes WHERE id = ?', (user_meme_id,))
        conn.commit()


def update_user_meme(user_meme_id: int, text: str = None, image_path: str = None, tags: str = None):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        if text is not None:
            c.execute('UPDATE user_memes SET text = ? WHERE id = ?', (text, user_meme_id))
        if image_path is not None:
            c.execute('UPDATE user_memes SET image_path = ? WHERE id = ?', (image_path, user_meme_id))
        if tags is not None:
            c.execute('UPDATE user_memes SET tags = ? WHERE id = ?', (tags, user_meme_id))
        conn.commit()


def fetch_user_meme_by_id(user_meme_id: int):
    with closing(sqlite3.connect(DB_PATH)) as conn:
        c = conn.cursor()
        c.execute('SELECT id, user_id, text, image_path, tags, created_at FROM user_memes WHERE id = ?', (user_meme_id,))
        return c.fetchone()
