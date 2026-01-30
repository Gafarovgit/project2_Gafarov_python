#!/usr/bin/env python3
"""
Основной модуль примитивной базы данных.
Точка входа в приложение.
"""
from .engine import run


def main() -> None:
    """Основная функция приложения."""
    run()


if __name__ == "__main__":
    main()
