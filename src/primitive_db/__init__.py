"""
Примитивная база данных - учебный проект.
"""

__version__ = "0.1.0"
__author__ = "Artem Gafarov"

# Импортируем основные функции для удобства
from .constants import DATA_DIR, DB_META_PATH, SQL_KEYWORDS, SUPPORTED_TYPES
from .core import (
    create_table,
    delete_data,
    drop_table,
    get_table_info,
    insert_data,
    list_tables,
    select_data,
    update_data,
)
from .decorators import cache_result, confirm_action, handle_db_errors, log_time
from .engine import run
from .parser import parse_command, parse_set, parse_values, parse_where
from .utils import load_metadata, load_table_data, save_metadata, save_table_data

__all__ = [
    'main',
    'run',
    'create_table',
    'drop_table',
    'list_tables',
    'get_table_info',
    'insert_data',
    'select_data',
    'update_data',
    'delete_data',
    'load_metadata',
    'save_metadata',
    'load_table_data',
    'save_table_data',
    'parse_command',
    'parse_insert',
    'parse_select',
    'parse_update',
    'parse_delete',
    'parse_where_condition',
    'parse_set_condition',
    'handle_db_errors',
    'log_time',
    'confirm_action',
    'SUPPORTED_TYPES',
    'DB_META_PATH',
    'DATA_DIR',
    'SQL_KEYWORDS'
]