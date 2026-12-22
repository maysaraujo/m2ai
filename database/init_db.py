from pathlib import Path
import sqlite3

DATABASE_DIR = Path(__file__).resolve().parent
BASE_DIR = DATABASE_DIR.parent

SCHEMA_PATH = DATABASE_DIR / 'schema.sql'
DB_PATH = BASE_DIR / 'data' / 'm2.db'

connection = sqlite3.connect(DB_PATH)
connection.execute('PRAGMA foreign_keys = ON')

schema = SCHEMA_PATH.read_text(encoding="utf-8")

connection.executescript(schema)
connection.commit()
connection.close()
