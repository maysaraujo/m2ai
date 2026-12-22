CREATE TABLE IF NOT EXISTS apartments (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  total_area_m2 REAL NOT NULL CHECK (total_area_m2 > 0)
);

CREATE TABLE IF NOT EXISTS rooms (
  id INTEGER PRIMARY KEY,
  apartment_id INTEGER NOT NULL REFERENCES apartments(id),
  name TEXT NOT NULL,
  area_m2 REAL NOT NULL CHECK (area_m2 > 0),
  nominal_width_cm INTEGER CHECK (nominal_width_cm > 0),
  nominal_length_cm INTEGER CHECK (nominal_length_cm > 0)
);

CREATE TABLE IF NOT EXISTS available_spaces (
  id INTEGER PRIMARY KEY,
  room_id INTEGER NOT NULL REFERENCES rooms(id),
  name TEXT NOT NULL,
  width_cm INTEGER NOT NULL CHECK (width_cm > 0),
  depth_cm INTEGER NOT NULL CHECK (depth_cm > 0),
  height_cm INTEGER CHECK (height_cm > 0)
);

CREATE TABLE IF NOT EXISTS wishlist (
  id INTEGER PRIMARY KEY,
  room_id INTEGER NOT NULL REFERENCES rooms(id),
  name TEXT NOT NULL,
  width_cm INTEGER CHECK (width_cm > 0),
  depth_cm INTEGER CHECK (depth_cm > 0),
  height_cm INTEGER CHECK (height_cm > 0),
  price_cents INTEGER CHECK (price_cents >= 0),
  url TEXT,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'purchased'))
);
