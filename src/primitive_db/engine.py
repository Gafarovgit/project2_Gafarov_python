"""
Игровой цикл и парсинг команд базы данных.
"""
import shlex
from typing import List

from . import core, utils

DB_META_PATH = "db_meta.json"


def print_help() -> None:
    """Выводит справочную информацию."""
    print("\n***Процесс работы с таблицей***")
    print("Функции:")
    print("<command> create_table <имя_таблицы> <столбец1:тип> .. - создать таблицу")
    print("<command> list_tables - показать список всех таблиц")
    print("<command> drop_table <имя_таблицы> - удалить таблицу")
    print("\nОбщие команды:")
    print("<command> exit - выход из программы")
    print("<command> help - справочная информация\n")


def print_welcome() -> None:
    """Выводит приветственное сообщение."""
    print("\n***База данных***")
    print_help()


def parse_columns(args: List[str]) -> List[str]:
    """
    Парсит аргументы столбцов из командной строки.
    
    Args:
        args: Список аргументов командной строки
        
    Returns:
        Список столбцов в формате 'имя:тип'
    """
    columns = []
    for arg in args:
        if ':' in arg:
            columns.append(arg)
    return columns


def run() -> None:
    """Основной цикл программы."""
    print_welcome()
    
    while True:
        try:
            # Загружаем актуальные метаданные
            metadata = utils.load_metadata(DB_META_PATH)
            
            # Запрашиваем команду
            user_input = input(">>>Введите команду: ").strip()
            if not user_input:
                continue
                
            # Парсим команду
            parts = shlex.split(user_input)
            command = parts[0].lower()
            
            if command == "exit":
                print("Выход из программы.")
                break
                
            elif command == "help":
                print_help()
                
            elif command == "create_table":
                if len(parts) < 3:
                    print("Ошибка: Недостаточно аргументов.")
                    print("Формат: create_table <имя_таблицы> <столбец1:тип> ...")
                    continue
                    
                table_name = parts[1]
                columns = parse_columns(parts[2:])
                
                if not columns:
                    print("Ошибка: Не указаны столбцы.")
                    continue
                    
                try:
                    metadata = core.create_table(metadata, table_name, columns)
                    utils.save_metadata(DB_META_PATH, metadata)
                    
                    # Формируем строку со столбцами для вывода
                    column_strs = [f'{col["name"]}:{col["type"]}' 
                                 for col in metadata[table_name]["columns"]]
                    print(f'Таблица "{table_name}" успешно создана '
                          f'со столбцами: {", ".join(column_strs)}')
                except ValueError as e:
                    print(f"Ошибка: {e}")
                    
            elif command == "drop_table":
                if len(parts) < 2:
                    print("Ошибка: Не указано имя таблицы.")
                    print("Формат: drop_table <имя_таблицы>")
                    continue
                    
                table_name = parts[1]
                
                try:
                    metadata = core.drop_table(metadata, table_name)
                    utils.save_metadata(DB_META_PATH, metadata)
                    print(f'Таблица "{table_name}" успешно удалена.')
                except ValueError as e:
                    print(f"Ошибка: {e}")
                    
            elif command == "list_tables":
                tables = core.list_tables(metadata)
                if tables:
                    for table in tables:
                        print(f"- {table}")
                else:
                    print("В базе данных нет таблиц.")
                    
            else:
                print(f"Функции '{command}' нет. Попробуйте снова.")
                
        except KeyboardInterrupt:
            print("\nПрограмма прервана пользователем.")
            break
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")