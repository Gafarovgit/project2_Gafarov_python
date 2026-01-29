"""
Основная логика работы с таблицами базы данных.
"""
from typing import Any, Dict, List

SUPPORTED_TYPES = {"int", "str", "bool"}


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
    # Проверяем существование таблицы
    if table_name in metadata:
        raise ValueError(f'Таблица "{table_name}" уже существует.')
    
    # Парсим столбцы
    parsed_columns = []
    for column in columns:
        if ':' not in column:
            raise ValueError(f'Некорректный формат столбца: {column}')
        
        name, col_type = column.split(':', 1)
        col_type = col_type.lower()
        
        if col_type not in SUPPORTED_TYPES:
            raise ValueError(f'Неподдерживаемый тип данных: {col_type}. '
                           f'Доступные типы: {", ".join(SUPPORTED_TYPES)}')
        
        parsed_columns.append({"name": name, "type": col_type})
    
    # Добавляем ID столбец в начало
    parsed_columns.insert(0, {"name": "ID", "type": "int"})
    
    # Сохраняем в метаданные
    metadata[table_name] = {
        "columns": parsed_columns,
        "data": []  # Здесь будут храниться данные
    }
    
    return metadata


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


def list_tables(metadata: Dict[str, Any]) -> List[str]:
    """
    Возвращает список всех таблиц в базе данных.
    
    Args:
        metadata: Текущие метаданные базы данных
        
    Returns:
        Список имен таблиц
    """
    return list(metadata.keys())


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
    
    return metadata[table_name]