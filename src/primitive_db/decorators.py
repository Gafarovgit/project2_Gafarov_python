"""
Декораторы для примитивной базы данных.
"""
import functools
import json
import os
import time
from typing import Any, Callable, Dict


def handle_db_errors(func: Callable) -> Callable:
    """
    Декоратор для обработки ошибок базы данных.
    
    Args:
        func: Функция для обертывания
        
    Returns:
        Обернутая функция с обработкой ошибок
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        try:
            return func(*args, **kwargs)
        except (ValueError, KeyError, TypeError) as e:
            raise ValueError(f"Database error: {e}")
        except Exception as e:
            raise Exception(f"Unexpected error: {e}")
    return wrapper


def log_time(func: Callable) -> Callable:
    """
    Декоратор для логирования времени выполнения.
    
    Args:
        func: Функция для обертывания
        
    Returns:
        Обернутая функция с замером времени
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print(f"Operation '{func.__name__}' took {end_time - start_time:.4f} seconds")
        return result
    return wrapper


def confirm_action(action: str) -> Callable:
    """
    Декоратор для подтверждения действий.
    
    Args:
        action: Описание действия для подтверждения
        
    Returns:
        Декоратор функции
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            print(f"Вы собираетесь: {action}")
            response = input("Вы уверены? (yes/no): ").strip().lower()
            if response in ["yes", "y", "да", "д"]:
                return func(*args, **kwargs)
            else:
                print("Действие отменено.")
                return None
        return wrapper
    return decorator


# Функция с замыканием для кэширования метаданных
def create_metadata_cache() -> Callable[[str], Dict]:
    """
    Создает замыкание для кэширования метаданных.
    
    Returns:
        Функция для получения кэшированных метаданных
    """
    cache = None
    last_modified = 0
    
    def get_cached_metadata(filepath: str) -> Dict:
        """
        Возвращает кэшированные метаданные или загружает их из файла.
        
        Args:
            filepath: Путь к файлу метаданных
            
        Returns:
            Словарь с метаданными
        """
        nonlocal cache, last_modified
        
        try:
            current_modified = os.path.getmtime(filepath)
            if cache is None or current_modified > last_modified:
                # Загружаем из файла
                with open(filepath, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                cache = data if isinstance(data, dict) else {}
                last_modified = current_modified
                return cache
        except (FileNotFoundError, json.JSONDecodeError):
            cache = {}
            last_modified = time.time()
        
        return cache
    
    return get_cached_metadata


# Создаем экземпляр кэширующей функции
get_cached_metadata = create_metadata_cache()