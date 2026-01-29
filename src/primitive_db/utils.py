"""
Вспомогательные функции для работы с файлами.
"""
import json
from typing import Any, Dict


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