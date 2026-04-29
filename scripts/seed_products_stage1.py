"""Seed script for KR4 task 9.1 step 5 (after revision 0001)."""

import os
import sys

from sqlalchemy import text

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.database import engine


def run() -> None:
    rows = [
        {'title': 'Keyboard', 'price': 1990.0, 'count': 10},
        {'title': 'Mouse', 'price': 1290.0, 'count': 20},
    ]

    with engine.begin() as connection:
        connection.execute(
            text('INSERT INTO products (title, price, count) VALUES (:title, :price, :count)'),
            rows,
        )

    print('Added 2 products into products table.')


if __name__ == '__main__':
    run()
