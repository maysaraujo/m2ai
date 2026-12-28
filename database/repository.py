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

def get_room(room_id: int) -> dict | None:
  connection = sqlite3.connect(DB_PATH)
  connection.row_factory = sqlite3.Row

  try:
    cursor = connection.cursor()
    cursor.execute("SELECT id, apartment_id, name, area_m2, nominal_width_cm, nominal_length_cm FROM rooms WHERE id = ?", (room_id,))
    room = cursor.fetchone()

    if room:
      return dict(room)
    return None
  finally:
    connection.close()

def list_available_spaces(room_id: int) -> list[dict]:
  connection = sqlite3.connect(DB_PATH)
  connection.row_factory = sqlite3.Row

  try:
    cursor = connection.cursor()
    cursor.execute("SELECT id, room_id, name, width_cm, depth_cm, height_cm FROM available_spaces WHERE room_id = ?", (room_id,))

    available_spaces = cursor.fetchall()
    return [dict(available_space) for available_space in available_spaces]
  finally:
    connection.close()

def check_furniture_fit(furniture: dict, available_space: dict) -> str:
  required_furniture_dimensions = ("width_cm", "depth_cm")
  required_space_dimensions = ("width_cm", "depth_cm")

  if any(furniture.get(dimension) is None for dimension in required_furniture_dimensions):
    return "informações insuficientes"

  if any(available_space.get(dimension) is None for dimension in required_space_dimensions):
    return "informações insuficientes"

  furniture_width = furniture["width_cm"]
  furniture_depth = furniture["depth_cm"]
  space_width = available_space["width_cm"]
  space_depth = available_space["depth_cm"]

  dimensions = (furniture_width, furniture_depth, space_width, space_depth)
  if any(type(dimension) is not int for dimension in dimensions):
    return "medidas inválidas"

  if any(dimension <= 0 for dimension in dimensions):
    return "medidas inválidas"

  fits_without_rotation = (
    furniture_width <= space_width and furniture_depth <= space_depth
  )
  fits_with_rotation = (
    furniture_depth <= space_width and furniture_width <= space_depth
  )

  furniture_height = furniture.get("height_cm")
  space_height = available_space.get("height_cm")

  if furniture_height is not None and space_height is not None:
    if type(furniture_height) is not int or type(space_height) is not int:
      return "medidas inválidas"
    if furniture_height <= 0 or space_height <= 0:
      return "medidas inválidas"
    if furniture_height > space_height:
      return "incompatível por altura"
  elif furniture_height is not None and (
    type(furniture_height) is not int or furniture_height <= 0
  ):
    return "medidas inválidas"
  elif space_height is not None and (
    type(space_height) is not int or space_height <= 0
  ):
    return "medidas inválidas"

  if fits_without_rotation or fits_with_rotation:
    return "compatibilidade dimensional preliminar"

  return "incompatível"

def add_to_wishlist(
  room_id: int,
  name: str,
  width_cm: int | None = None,
  depth_cm: int | None = None,
  height_cm: int | None = None,
  price_cents: int | None = None,
  url: str | None = None,
) -> int:
  if not name.strip():
    raise ValueError("O nome do item é obrigatório.")

  for dimension_name, dimension in (
    ("width_cm", width_cm),
    ("depth_cm", depth_cm),
    ("height_cm", height_cm),
  ):
    if dimension is not None and dimension <= 0:
      raise ValueError(f"{dimension_name} deve ser maior que zero.")

  if price_cents is not None and price_cents < 0:
    raise ValueError("O valor não pode ser negativo.")

  connection = sqlite3.connect(DB_PATH)
  connection.execute("PRAGMA foreign_keys = ON")

  try:
    cursor = connection.execute(
      """
      INSERT INTO wishlist (
        room_id, name, width_cm, depth_cm, height_cm, price_cents, url
      )
      VALUES (?, ?, ?, ?, ?, ?, ?)
      """,
      (room_id, name.strip(), width_cm, depth_cm, height_cm, price_cents, url),
    )
    connection.commit()
    return cursor.lastrowid
  except Exception:
    connection.rollback()
    raise
  finally:
    connection.close()

def list_wishlist() -> list[dict]:
  connection = sqlite3.connect(DB_PATH)
  connection.row_factory = sqlite3.Row

  try:
    cursor = connection.execute(
      """
      SELECT id, room_id, name, width_cm, depth_cm, height_cm,
             price_cents, url, status
      FROM wishlist
      ORDER BY id
      """
    )
    items = cursor.fetchall()
    return [dict(item) for item in items]
  finally:
    connection.close()

def get_wishlist_total() -> dict[str, int]:
  connection = sqlite3.connect(DB_PATH)

  try:
    result = connection.execute(
      """
      SELECT
        COALESCE(SUM(price_cents), 0) AS known_total_cents,
        COUNT(*) - COUNT(price_cents) AS items_without_price
      FROM wishlist
      """
    ).fetchone()
    return dict(zip(("known_total_cents", "items_without_price"), result))
  finally:
    connection.close()
