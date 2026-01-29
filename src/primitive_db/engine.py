"""
Игровой цикл и парсинг команд базы данных.
"""
from typing import List

from prettytable import PrettyTable

from . import core, parser, utils
from .decorators import get_cached_metadata, handle_db_errors

DB_META_PATH = "db_meta.json"


def print_help() -> None:
    """Выводит справочную информацию для режима работы с данными."""
    print("Функции:")
    print("<command> insert into <имя_таблицы> values (<значение1>, <значение2>, ...) - создать запись.")
    print("<command> select from <имя_таблицы> where <столбец> = <значение> - прочитать записи по условию.")
    print("<command> select from <имя_таблицы> - прочитать все записи.")
    print("<command> update <имя_таблицы> set <столбец1> = <новое_значение1> where <столбец_условия> = <значение_условия> - обновить запись.")
    print("<command> delete from <имя_таблицы> where <столбец> = <значение> - удалить запись.")
    print("<command> info <имя_таблицы> - вывести информацию о таблице.")
    print("<command> create_table <имя_таблицы> <столбец1:тип> <столбец2:тип> ... - создать таблицу.")
    print("<command> drop_table <имя_таблицы> - удалить таблицу.")
    print("<command> list_tables - показать список всех таблиц.")
    print("\nОбщие команды:")
    print("<command> exit - выход из программы")
    print("<command> help - справочная информация\n")


def print_welcome() -> None:
    """Выводит приветственное сообщение."""
    print("\n***Операции с данными***")
    print_help()


def display_table_data(data: List[dict], columns: List[dict]) -> None:
    """
    Отображает данные таблицы в красивом формате.
    
    Args:
        data: Список записей
        columns: Список колонок таблицы
    """
    if not data:
        print("Нет данных для отображения.")
        return
    
    # Создаем таблицу
    table = PrettyTable()
    
    # Добавляем заголовки
    field_names = [col["name"] for col in columns]
    table.field_names = field_names
    
    # Добавляем строки
    for row in data:
        table_row = []
        for col in columns:
            col_name = col["name"]
            value = row.get(col_name, "")
            table_row.append(value)
        table.add_row(table_row)
    
    # Настраиваем выравнивание
    table.align = "l"
    
    print(table)


@handle_db_errors
def run() -> None:
    """Основной цикл программы."""
    print_welcome()
    
    # Загружаем метаданные один раз в начале
    metadata = get_cached_metadata(DB_META_PATH)
    print("База данных загружена. Готов к работе.\n")
    
    while True:
        try:
            # Запрашиваем команду
            user_input = input(">>>Введите команду: ").strip()
            if not user_input:
                continue
                
            # Парсим команду
            command, args = parser.parse_command(user_input)
            
            if command == "exit":
                print("Выход из программы.")
                break
                
            elif command == "help":
                print_help()
                
            elif command == "create_table":
                if len(args) < 2:
                    print("Ошибка: Недостаточно аргументов.")
                    print("Формат: create_table <имя_таблицы> <столбец1:тип> ...")
                    continue
                    
                table_name = args[0]
                columns = []
                for arg in args[1:]:
                    if ':' in arg:
                        columns.append(arg)
                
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
                if len(args) < 1:
                    print("Ошибка: Не указано имя таблицы.")
                    print("Формат: drop_table <имя_таблицы>")
                    continue
                    
                table_name = args[0]
                
                try:
                    result = core.drop_table(metadata, table_name)
                    # Проверяем: если drop_table вернул None (отмена), не сохраняем
                    if result is not None:
                        metadata = result
                        utils.save_metadata(DB_META_PATH, metadata)
                        print(f'Таблица "{table_name}" успешно удалена.')
                    else:
                        # Таблица не удалена, продолжаем с текущими метаданными
                        continue
                except ValueError as e:
                    print(f"Ошибка: {e}")
                    
            elif command == "list_tables":
                tables = core.list_tables(metadata)
                if tables:
                    for table in tables:
                        print(f"- {table}")
                else:
                    print("В базе данных нет таблиц.")
            
            elif command == "insert":
                try:
                    table_name, values = parser.parse_insert(args)
                    
                    # Вставляем данные
                    metadata = core.insert_data(metadata, table_name, values)
                    utils.save_metadata(DB_META_PATH, metadata)
                    
                    # Получаем ID новой записи
                    table_info = metadata[table_name]
                    data = table_info.get("data", [])
                    if data:
                        new_id = data[-1]["ID"]
                        print(f'Запись с ID={new_id} успешно добавлена в таблицу "{table_name}".')
                    
                except ValueError as e:
                    print(f"Ошибка: {e}")
                except Exception as e:
                    print(f"Ошибка при выполнении команды insert: {e}")
            
            elif command == "select":
                try:
                    table_name, where_condition = parser.parse_select(args)
                    
                    # Получаем данные
                    data = core.select_data(metadata, table_name, where_condition)
                    
                    # Получаем информацию о колонках таблицы
                    if table_name in metadata:
                        columns = metadata[table_name]["columns"]
                        
                        # Отображаем данные
                        display_table_data(data, columns)
                    else:
                        print(f'Таблица "{table_name}" не существует.')
                        
                except ValueError as e:
                    print(f"Ошибка: {e}")
                except Exception as e:
                    print(f"Ошибка при выполнении команды select: {e}")
            
            elif command == "update":
                try:
                    table_name, set_condition, where_condition = parser.parse_update(args)
                    
                    # Обновляем данные
                    metadata = core.update_data(metadata, table_name, set_condition, where_condition)
                    utils.save_metadata(DB_META_PATH, metadata)
                    
                    print(f'Данные в таблице "{table_name}" успешно обновлены.')
                    
                except ValueError as e:
                    print(f"Ошибка: {e}")
                except Exception as e:
                    print(f"Ошибка при выполнении команды update: {e}")
            
            elif command == "delete":
                try:
                    table_name, where_condition = parser.parse_delete(args)
                    
                    # Удаляем данные
                    metadata = core.delete_data(metadata, table_name, where_condition)
                    utils.save_metadata(DB_META_PATH, metadata)
                    
                    print(f'Данные из таблицы "{table_name}" успешно удалены.')
                    
                except ValueError as e:
                    print(f"Ошибка: {e}")
                except Exception as e:
                    print(f"Ошибка при выполнении команды delete: {e}")
            
            elif command == "info":
                if len(args) < 1:
                    print("Ошибка: Не указано имя таблицы.")
                    print("Формат: info <имя_таблицы>")
                    continue
                    
                table_name = args[0]
                
                try:
                    info = core.get_table_info(metadata, table_name)
                    
                    print(f'Таблица: {info["name"]}')
                    
                    # Форматируем строку со столбцами
                    column_strs = [f'{col["name"]}:{col["type"]}' 
                                 for col in info["columns"]]
                    print(f'Столбцы: {", ".join(column_strs)}')
                    print(f'Количество записей: {info["row_count"]}')
                    
                except ValueError as e:
                    print(f"Ошибка: {e}")
            
            else:
                print(f"Команды '{command}' не существует. Введите 'help' для справки.")
                
        except KeyboardInterrupt:
            print("\nПрограмма прервана пользователем.")
            break
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")