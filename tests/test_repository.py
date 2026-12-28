import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database.repository import (
    add_to_wishlist,
    check_furniture_fit,
    get_wishlist_total,
    list_wishlist,
)


class CheckFurnitureFitTests(unittest.TestCase):
    def test_fits_without_rotation(self):
        furniture = {"width_cm": 100, "depth_cm": 50}
        available_space = {"width_cm": 120, "depth_cm": 60}

        result = check_furniture_fit(furniture, available_space)

        self.assertEqual(result, "compatibilidade dimensional preliminar")

    def test_fits_with_rotation(self):
        furniture = {"width_cm": 100, "depth_cm": 80}
        available_space = {"width_cm": 90, "depth_cm": 110}

        result = check_furniture_fit(furniture, available_space)

        self.assertEqual(result, "compatibilidade dimensional preliminar")

    def test_does_not_fit(self):
        furniture = {"width_cm": 100, "depth_cm": 80}
        available_space = {"width_cm": 90, "depth_cm": 70}

        result = check_furniture_fit(furniture, available_space)

        self.assertEqual(result, "incompatível")

    def test_missing_dimension_returns_insufficient_information(self):
        furniture = {"width_cm": None, "depth_cm": 80}
        available_space = {"width_cm": 90, "depth_cm": 70}

        result = check_furniture_fit(furniture, available_space)

        self.assertEqual(result, "informações insuficientes")

    def test_too_tall_furniture_is_incompatible(self):
        furniture = {"width_cm": 100, "depth_cm": 80, "height_cm": 200}
        available_space = {"width_cm": 120, "depth_cm": 90, "height_cm": 180}

        result = check_furniture_fit(furniture, available_space)

        self.assertEqual(result, "incompatível por altura")

    def test_rejects_non_integer_dimensions(self):
        for invalid_dimension in ("100", True, 100.5):
            with self.subTest(invalid_dimension=invalid_dimension):
                furniture = {"width_cm": invalid_dimension, "depth_cm": 50}
                available_space = {"width_cm": 120, "depth_cm": 60}

                result = check_furniture_fit(furniture, available_space)

                self.assertEqual(result, "medidas inválidas")

    def test_rejects_invalid_optional_height(self):
        furniture = {"width_cm": 100, "depth_cm": 50, "height_cm": True}
        available_space = {"width_cm": 120, "depth_cm": 60, "height_cm": 180}

        result = check_furniture_fit(furniture, available_space)

        self.assertEqual(result, "medidas inválidas")


class AddToWishlistTests(unittest.TestCase):
    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_directory.name) / "test.db"
        connection = sqlite3.connect(self.database_path)
        try:
            connection.executescript(
                """
                CREATE TABLE rooms (
                    id INTEGER PRIMARY KEY
                );
                CREATE TABLE wishlist (
                    id INTEGER PRIMARY KEY,
                    room_id INTEGER NOT NULL REFERENCES rooms(id),
                    name TEXT NOT NULL,
                    width_cm INTEGER CHECK (width_cm > 0),
                    depth_cm INTEGER CHECK (depth_cm > 0),
                    height_cm INTEGER CHECK (height_cm > 0),
                    price_cents INTEGER CHECK (price_cents >= 0),
                    url TEXT,
                    status TEXT NOT NULL DEFAULT 'pending'
                );
                INSERT INTO rooms (id) VALUES (1);
                """
            )
        finally:
            connection.close()

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_adds_item_and_returns_its_id(self):
        with patch("database.repository.DB_PATH", self.database_path):
            item_id = add_to_wishlist(
                room_id=1,
                name="Sofá",
                width_cm=180,
                depth_cm=80,
                price_cents=250000,
            )

        connection = sqlite3.connect(self.database_path)
        try:
            item = connection.execute(
                "SELECT room_id, name, width_cm, depth_cm, height_cm, "
                "price_cents, url, status FROM wishlist WHERE id = ?",
                (item_id,),
            ).fetchone()
        finally:
            connection.close()

        self.assertEqual(item, (1, "Sofá", 180, 80, None, 250000, None, "pending"))

    def test_rejects_non_positive_dimension(self):
        with patch("database.repository.DB_PATH", self.database_path):
            with self.assertRaises(ValueError):
                add_to_wishlist(room_id=1, name="Mesa", width_cm=0)

    def test_rejects_negative_price(self):
        with patch("database.repository.DB_PATH", self.database_path):
            with self.assertRaises(ValueError):
                add_to_wishlist(room_id=1, name="Mesa", price_cents=-1)

    def test_rejects_unknown_room_and_rolls_back(self):
        with patch("database.repository.DB_PATH", self.database_path):
            with self.assertRaises(sqlite3.IntegrityError):
                add_to_wishlist(room_id=999, name="Mesa")

        connection = sqlite3.connect(self.database_path)
        try:
            item_count = connection.execute(
                "SELECT COUNT(*) FROM wishlist"
            ).fetchone()[0]
        finally:
            connection.close()

        self.assertEqual(item_count, 0)


class WishlistQueryTests(unittest.TestCase):
    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_directory.name) / "wishlist.db"
        connection = sqlite3.connect(self.database_path)
        try:
            connection.executescript(
                """
                CREATE TABLE wishlist (
                    id INTEGER PRIMARY KEY,
                    room_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    width_cm INTEGER,
                    depth_cm INTEGER,
                    height_cm INTEGER,
                    price_cents INTEGER,
                    url TEXT,
                    status TEXT NOT NULL DEFAULT 'pending'
                );
                """
            )
        finally:
            connection.close()

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_empty_wishlist_returns_empty_list_and_zero_total(self):
        with patch("database.repository.DB_PATH", self.database_path):
            items = list_wishlist()
            total = get_wishlist_total()

        self.assertEqual(items, [])
        self.assertEqual(
            total,
            {"known_total_cents": 0, "items_without_price": 0},
        )

    def test_lists_items_and_totals_only_known_prices(self):
        connection = sqlite3.connect(self.database_path)
        try:
            connection.executemany(
                "INSERT INTO wishlist (room_id, name, price_cents) VALUES (?, ?, ?)",
                [(1, "Sofá", 120000), (1, "Mesa", None), (1, "Luminária", 4500)],
            )
            connection.commit()
        finally:
            connection.close()

        with patch("database.repository.DB_PATH", self.database_path):
            items = list_wishlist()
            total = get_wishlist_total()

        self.assertEqual([item["name"] for item in items], ["Sofá", "Mesa", "Luminária"])
        self.assertIsNone(items[1]["price_cents"])
        self.assertEqual(
            total,
            {"known_total_cents": 124500, "items_without_price": 1},
        )


if __name__ == "__main__":
    unittest.main()
