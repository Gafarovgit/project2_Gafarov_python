"""
Основная логика работы с таблицами базы данных.
"""
from typing import Any, Dict, List, Optional

from . import constants
from .decorators import confirm_action, handle_db_errors, log_time
from .parser import parse_set_condition, parse_where_condition

# ==================== ФУНКЦИИ УПРАВЛЕНИЯ ТАБЛИЦАМИ ====================

@handle_db_errors
@log_time
def create_table(
    metadata: Dict[str, Any], 
    table_name: str, 
    columns: List[str]
) -> Dict[str, Any]:
    """
    Создает новую таблицу в метаданных.
    
    Args:
        metadata: Текущие метаданные базы данных
        table_name: Имя таблицы для создания
        columns: Список столбцов в формате 'имя:тип'
        
    Returns:
        Обновленные метаданные
        
    Raises:
        ValueError: Если таблица уже существует или указан неверный тип
    """
    # Проверяем существование таблица
    if table_name in metadata:
        raise ValueError(f'Таблица "{table_name}" уже существует.')
    
    # Парсим столбцы
    parsed_columns = []
    for column in columns:
        if ':' not in column:
            raise ValueError(f'Некорректный формат столбца: {column}')
        
        name, col_type = column.split(':', 1)
        col_type = col_type.lower()
        
        if col_type not in constants.SUPPORTED_TYPES:
            raise ValueError(f'Неподдерживаемый тип данных: {col_type}. '
                           f'Доступные типы: {", ".join(constants.SUPPORTED_TYPES)}')
        
        parsed_columns.append({"name": name, "type": col_type})
    
    # Добавляем ID столбец в начало
    parsed_columns.insert(0, {"name": "ID", "type": "int"})
    
    # Сохраняем в метаданные
    metadata[table_name] = {
        "columns": parsed_columns,
        "data": []  # Здесь будут храниться данные
    }
    
    return metadata


@confirm_action("удалить таблицу")
@handle_db_errors
@log_time
def drop_table(metadata: Dict[str, Any], table_name: str) -> Dict[str, Any]:
    """
    Удаляет таблицу из метаданных.
    
    Args:
        metadata: Текущие метаданные базы данных
        table_name: Имя таблицы для удаления
        
    Returns:
        Обновленные метаданные
        
    Raises:
        ValueError: Если таблица не существует
    """
    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')
    
    del metadata[table_name]
    return metadata


@handle_db_errors
@log_time
def list_tables(metadata: Dict[str, Any]) -> List[str]:
    """
    Возвращает список всех таблиц в базе данных.
    
    Args:
        metadata: Текущие метаданные базы данных
        
    Returns:
        Список имен таблиц
    """
    return list(metadata.keys())


@handle_db_errors
@log_time
def get_table_info(metadata: Dict[str, Any], table_name: str) -> Dict[str, Any]:
    """
    Возвращает информацию о таблице.
    
    Args:
        metadata: Текущие метаданные базы данных
        table_name: Имя таблицы
        
    Returns:
        Информация о таблице
        
    Raises:
        ValueError: Если таблица не существует
    """
    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')
    
    table_info = metadata[table_name]
    columns = table_info["columns"]
    data = table_info.get("data", [])
    
    return {
        "name": table_name,
        "columns": columns,
        "row_count": len(data)
    }


# ==================== CRUD ОПЕРАЦИИ ====================

@handle_db_errors
@log_time
def insert_data(
    metadata: Dict[str, Any],
    table_name: str,
    values: List[str]
) -> Dict[str, Any]:
    """
    Вставляет данные в таблицу.
    
    Args:
        metadata: Текущие метаданные базы данных
        table_name: Имя таблицы
        values: Список значений для вставки
        
    Returns:
        Обновленные метаданные
        
    Raises:
        ValueError: Если таблица не существует или неверные данные
    """
    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')
    
    table_info = metadata[table_name]
    columns = table_info["columns"]
    data = table_info.get("data", [])
    
    # Проверяем количество значений (без ID)
    if len(values) != len(columns) - 1:
        expected = len(columns) - 1
        raise ValueError(f"Ожидается {expected} значений, получено {len(values)}")
    
    # Создаем новую запись
    record = {}
    
    # Генерируем ID
    if data:
        last_id = max(row.get("ID", 0) for row in data)
        new_id = last_id + 1
    else:
        new_id = 1
    
    record["ID"] = new_id
    
    # Заполняем остальные поля (пропускаем ID столбец)
    for i, column in enumerate(columns[1:], 0):  # начинаем с 1 чтобы пропустить ID
        col_name = column["name"]
        col_type = column["type"]
        
        # Конвертируем значение в правильный тип
        str_value = values[i]
        record[col_name] = convert_value(str_value, col_type)
    
    # Добавляем запись
    table_info.setdefault("data", []).append(record)
    
    return metadata


@handle_db_errors
@log_time
def select_data(
    metadata: Dict[str, Any],
    table_name: str,
    where_condition: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Выбирает данные из таблицы.
    
    Args:
        metadata: Текущие метаданные базы данных
        table_name: Имя таблицы
        where_condition: Условие фильтрации
        
    Returns:
        Список выбранных записей
        
    Raises:
        ValueError: Если таблица не существует
    """
    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')
    
    table_info = metadata[table_name]
    data = table_info.get("data", [])
    
    # Фильтруем данные по условию WHERE если есть
    if where_condition:
        try:
            column, operator, value = parse_where_condition(where_condition)
            filtered_data = []
            
            for record in data:
                if column in record:
                    record_value = record[column]
                    # Конвертируем значение условия в правильный тип
                    # Определяем тип на основе существующего значения
                    if isinstance(record_value, bool):
                        target_type = "bool"
                    elif isinstance(record_value, int):
                        target_type = "int"
                    else:
                        target_type = "str"
                    
                    condition_value = convert_value(value, target_type)
                    
                    # Проверяем условие
                    if operator == "=" and record_value == condition_value:
                        filtered_data.append(record)
                    elif operator == ">" and record_value > condition_value:
                        filtered_data.append(record)
                    elif operator == "<" and record_value < condition_value:
                        filtered_data.append(record)
                    elif operator == ">=" and record_value >= condition_value:
                        filtered_data.append(record)
                    elif operator == "<=" and record_value <= condition_value:
                        filtered_data.append(record)
                    elif operator == "!=" and record_value != condition_value:
                        filtered_data.append(record)
            
            return filtered_data
        except ValueError:
            # Если не удалось распарсить условие, возвращаем все данные
            return data
    else:
        return data


@handle_db_errors
@log_time
def update_data(
    metadata: Dict[str, Any],
    table_name: str,
    set_condition: str,
    where_condition: Optional[str] = None
) -> Dict[str, Any]:
    """
    Обновляет данные в таблице.
    
    Args:
        metadata: Текущие метаданные базы данных
        table_name: Имя таблицы
        set_condition: Условие обновления (column=value)
        where_condition: Условие фильтрации
        
    Returns:
        Обновленные метаданные
        
    Raises:
        ValueError: Если таблица не существует
    """
    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')
    
    table_info = metadata[table_name]
    data = table_info.get("data", [])
    
    # Парсим условие SET
    set_column, set_value = parse_set_condition(set_condition)
    
    # Находим тип столбца для конвертации
    column_types = {col["name"]: col["type"] for col in table_info["columns"]}
    if set_column not in column_types:
        raise ValueError(f'Столбец "{set_column}" не существует в таблице "{table_name}"')
    
    target_type = column_types[set_column]
    converted_value = convert_value(set_value, target_type)
    
    updated_count = 0
    
    for record in data:
        # Проверяем условие WHERE если есть
        if where_condition:
            try:
                where_column, operator, where_value = parse_where_condition(where_condition)
                
                if where_column in record:
                    record_value = record[where_column]
                    # Определяем тип значения для конвертации
                    if isinstance(record_value, bool):
                        where_type = "bool"
                    elif isinstance(record_value, int):
                        where_type = "int"
                    else:
                        where_type = "str"
                    
                    condition_value = convert_value(where_value, where_type)
                    
                    # Проверяем условие
                    matches = False
                    if operator == "=" and record_value == condition_value:
                        matches = True
                    elif operator == ">" and record_value > condition_value:
                        matches = True
                    elif operator == "<" and record_value < condition_value:
                        matches = True
                    elif operator == ">=" and record_value >= condition_value:
                        matches = True
                    elif operator == "<=" and record_value <= condition_value:
                        matches = True
                    elif operator == "!=" and record_value != condition_value:
                        matches = True
                    
                    if matches:
                        record[set_column] = converted_value
                        updated_count += 1
            except ValueError:
                # Если не удалось распарсить условие WHERE, пропускаем запись
                continue
        else:
            # Обновляем все записи если нет условия WHERE
            record[set_column] = converted_value
            updated_count += 1
    
    return metadata


@handle_db_errors
@log_time
def delete_data(
    metadata: Dict[str, Any],
    table_name: str,
    where_condition: Optional[str] = None
) -> Dict[str, Any]:
    """
    Удаляет данные из таблицы.
    
    Args:
        metadata: Текущие метаданные базы данных
        table_name: Имя таблицы
        where_condition: Условие фильтрации
        
    Returns:
        Обновленные метаданные
        
    Raises:
        ValueError: Если таблица не существует
    """
    if table_name not in metadata:
        raise ValueError(f'Таблица "{table_name}" не существует.')
    
    table_info = metadata[table_name]
    data = table_info.get("data", [])
    
    if where_condition:
        # Фильтруем записи, которые НЕ соответствуют условию
        filtered_data = []
        deleted_count = 0
        
        for record in data:
            try:
                column, operator, value = parse_where_condition(where_condition)
                
                if column in record:
                    record_value = record[column]
                    # Определяем тип значения для конвертации
                    if isinstance(record_value, bool):
                        target_type = "bool"
                    elif isinstance(record_value, int):
                        target_type = "int"
                    else:
                        target_type = "str"
                    
                    condition_value = convert_value(value, target_type)
                    
                    # Проверяем условие
                    matches = False
                    if operator == "=" and record_value == condition_value:
                        matches = True
                    elif operator == ">" and record_value > condition_value:
                        matches = True
                    elif operator == "<" and record_value < condition_value:
                        matches = True
                    elif operator == ">=" and record_value >= condition_value:
                        matches = True
                    elif operator == "<=" and record_value <= condition_value:
                        matches = True
                    elif operator == "!=" and record_value != condition_value:
                        matches = True
                    
                    if not matches:
                        filtered_data.append(record)
                    else:
                        deleted_count += 1
                else:
                    # Если столбец не существует, оставляем запись
                    filtered_data.append(record)
            except ValueError:
                # Если не удалось распарсить условие, оставляем запись
                filtered_data.append(record)
        
        table_info["data"] = filtered_data
    else:
        # Удаляем все данные
        deleted_count = len(data)
        table_info["data"] = []
    
    return metadata


# Вспомогательная функция для конвертации значений
def convert_value(value: str, target_type: str) -> Any:
    """
    Конвертирует строковое значение в указанный тип.
    
    Args:
        value: Строковое значение
        target_type: Целевой тип (int, str, bool)
        
    Returns:
        Конвертированное значение
        
    Raises:
        ValueError: Если значение не может быть конвертировано
    """
    value = value.strip()
    
    if target_type == "int":
        try:
            return int(value)
        except ValueError:
            raise ValueError(f'Невозможно преобразовать "{value}" в int')
    
    elif target_type == "bool":
        value_lower = value.lower()
        if value_lower in ["true", "1", "yes", "да"]:
            return True
        elif value_lower in ["false", "0", "no", "нет"]:
            return False
        else:
            raise ValueError(f'Некорректное булево значение: "{value}"')
    
    else:  # str
        # Убираем кавычки если есть
        if (value.startswith('"') and value.endswith('"')) or \
           (value.startswith("'") and value.endswith("'")):
            return value[1:-1]
        return value