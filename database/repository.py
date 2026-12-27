from pathlib import Path
import sqlite3

DATABASE_DIR = Path(__file__).resolve().parent
BASE_DIR = DATABASE_DIR.parent
DB_PATH = BASE_DIR / 'data' / 'm2.db'

def get_apartment(apartment_id: int) -> dict | None:
  connection = sqlite3.connect(DB_PATH)
  connection.row_factory = sqlite3.Row

  try:
    cursor = connection.cursor()
    cursor.execute("SELECT id, name, total_area_m2 FROM apartments WHERE id = ?", (apartment_id,))
    apartment = cursor.fetchone()

    if apartment:
      return dict(apartment)
    return None
  finally:
    connection.close()

def list_rooms(apartment_id: int) -> list[dict]:
  connection = sqlite3.connect(DB_PATH)
  connection.row_factory = sqlite3.Row

  try:
    cursor = connection.cursor()
    cursor.execute("SELECT id, name, area_m2, nominal_width_cm, nominal_length_cm FROM rooms WHERE apartment_id = ?", (apartment_id,))

    rooms = cursor.fetchall()
    return [dict(room) for room in rooms]
  finally:
    connection.close()
