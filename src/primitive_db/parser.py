"""
Парсер команд для примитивной базы данных.
"""
import shlex
from typing import List, Optional, Tuple


def parse_command(user_input: str) -> Tuple[str, List[str]]:
    """
    Парсит введенную пользователем команду.
    
    Args:
        user_input: Строка, введенная пользователем
        
    Returns:
        Кортеж (команда, аргументы)
    """
    parts = shlex.split(user_input.strip())
    if not parts:
        return "", []
    
    command = parts[0].lower()
    args = parts[1:] if len(parts) > 1 else []
    
    return command, args


def parse_insert(args: List[str]) -> Tuple[str, List[str]]:
    """
    Парсит команду INSERT.
    
    Формат: insert into table_name values (value1, value2, ...)
    
    Args:
        args: Аргументы команды
        
    Returns:
        Кортеж (имя таблицы, список значений)
        
    Raises:
        ValueError: При синтаксической ошибке
    """
    if len(args) < 4:
        raise ValueError("Синтаксическая ошибка. Формат: insert into <table> values (value1, value2, ...)")
    
    if args[0].lower() != "into":
        raise ValueError("Ожидается ключевое слово 'into' после insert")
    
    table_name = args[1]
    
    if args[2].lower() != "values":
        raise ValueError("Ожидается ключевое слово 'values'")
    
    # Объединяем оставшиеся аргументы
    values_str = " ".join(args[3:])
    
    # Убираем скобки если есть
    if values_str.startswith("(") and values_str.endswith(")"):
        values_str = values_str[1:-1]
    
    # Парсим значения, учитывая кавычки
    values = []
    current_value = ""
    in_quotes = False
    quote_char = None
    
    for char in values_str:
        if char in ['"', "'"] and not in_quotes:
            in_quotes = True
            quote_char = char
            current_value += char
        elif char == quote_char and in_quotes:
            in_quotes = False
            current_value += char
        elif char == ',' and not in_quotes:
            values.append(current_value.strip())
            current_value = ""
        else:
            current_value += char
    
    if current_value:
        values.append(current_value.strip())
    
    return table_name, values


def parse_select(args: List[str]) -> Tuple[str, Optional[str]]:
    """
    Парсит команду SELECT.
    
    Формат: select from table_name [where column=value]
    
    Args:
        args: Аргументы команды
        
    Returns:
        Кортеж (имя таблицы, условие where)
        
    Raises:
        ValueError: При синтаксической ошибке
    """
    if len(args) < 2:
        raise ValueError("Синтаксическая ошибка. Формат: select from <table> [where condition]")
    
    if args[0].lower() != "from":
        raise ValueError("Ожидается ключевое слово 'from' после select")
    
    table_name = args[1]
    
    # Парсим условие WHERE если есть
    where_condition = None
    if len(args) > 3 and args[2].lower() == "where":
        where_condition = " ".join(args[3:])
    
    return table_name, where_condition


def parse_update(args: List[str]) -> Tuple[str, str, Optional[str]]:
    """
    Парсит команду UPDATE.
    
    Формат: update table_name set column=value [where condition]
    
    Args:
        args: Аргументы команды
        
    Returns:
        Кортеж (имя таблицы, условие set, условие where)
        
    Raises:
        ValueError: При синтаксической ошибке
    """
    if len(args) < 4:
        raise ValueError("Синтаксическая ошибка. Формат: update <table> set column=value [where condition]")
    
    table_name = args[0]
    
    if args[1].lower() != "set":
        raise ValueError("Ожидается ключевое слово 'set'")
    
    # Находим where если есть
    where_index = -1
    for i, arg in enumerate(args):
        if arg.lower() == "where":
            where_index = i
            break
    
    if where_index != -1:
        set_condition = " ".join(args[2:where_index])
        where_condition = " ".join(args[where_index+1:])
    else:
        set_condition = " ".join(args[2:])
        where_condition = None
    
    return table_name, set_condition, where_condition


def parse_delete(args: List[str]) -> Tuple[str, Optional[str]]:
    """
    Парсит команду DELETE.
    
    Формат: delete from table_name [where condition]
    
    Args:
        args: Аргументы команды
        
    Returns:
        Кортеж (имя таблицы, условие where)
        
    Raises:
        ValueError: При синтаксической ошибке
    """
    if len(args) < 2:
        raise ValueError("Синтаксическая ошибка. Формат: delete from <table> [where condition]")
    
    if args[0].lower() != "from":
        raise ValueError("Ожидается ключевое слово 'from' после delete")
    
    table_name = args[1]
    
    # Парсим условие WHERE если есть
    where_condition = None
    if len(args) > 3 and args[2].lower() == "where":
        where_condition = " ".join(args[3:])
    
    return table_name, where_condition


def parse_where_condition(condition: str) -> Tuple[str, str, str]:
    """
    Парсит условие WHERE.
    
    Поддерживает простые условия: column=value, column>value, column<value
    
    Args:
        condition: Строка условия
        
    Returns:
        Кортеж (имя колонки, оператор, значение)
    """
    operators = ["=", ">", "<", ">=", "<=", "!="]
    
    for op in operators:
        if op in condition:
            left, right = condition.split(op, 1)
            return left.strip(), op, right.strip()
    
    raise ValueError(f"Неподдерживаемый оператор в условии: {condition}")


def parse_set_condition(condition: str) -> Tuple[str, str]:
    """
    Парсит условие SET.
    
    Формат: column=value
    
    Args:
        condition: Строка условия
        
    Returns:
        Кортеж (имя колонки, значение)
    """
    if "=" not in condition:
        raise ValueError(f"Некорректный формат условия SET: {condition}")
    
    column, value = condition.split("=", 1)
    return column.strip(), value.strip()