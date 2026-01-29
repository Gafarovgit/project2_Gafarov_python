"""
Вспомогательные функции для работы с файлами.
"""
import json
import os
from typing import Any, Dict, List


def load_metadata(filepath: str) -> Dict[str, Any]:
    """
    Загружает метаданные из JSON-файла.
    
    Args:
        filepath: Путь к файлу с метаданными
        
    Returns:
        Словарь с метаданными или пустой словарь, если файл не найден
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


def save_metadata(filepath: str, data: Dict[str, Any]) -> None:
    """
    Сохраняет метаданные в JSON-файл.
    
    Args:
        filepath: Путь к файлу для сохранения
        data: Словарь с метаданными для сохранения
    """
    with open(filepath, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def load_table_data(table_name: str) -> List[Dict[str, Any]]:
    """
    Загружает данные таблицы из JSON-файла.
    
    Args:
        table_name: Имя таблицы
        
    Returns:
        Список записей таблицы или пустой список, если файл не найден
    """
    os.makedirs("data", exist_ok=True)
    filepath = f"data/{table_name}.json"
    
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_table_data(table_name: str, data: List[Dict[str, Any]]) -> None:
    """
    Сохраняет данные таблицы в JSON-файл.
    
    Args:
        table_name: Имя таблицы
        data: Список записей для сохранения
    """
    os.makedirs("data", exist_ok=True)
    filepath = f"data/{table_name}.json"
    
    with open(filepath, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
        