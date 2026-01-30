"""
Константы для примитивной базы данных.
"""

# Поддерживаемые типы данных
SUPPORTED_TYPES = {"int", "str", "bool"}

# Путь к файлу метаданных
DB_META_PATH = "db_meta.json"

# Путь к данным таблиц
DATA_DIR = "data"

# Ключевые слова SQL
SQL_KEYWORDS = {
    "INSERT": "insert",
    "INTO": "into",
    "VALUES": "values",
    "SELECT": "select",
    "FROM": "from",
    "WHERE": "where",
    "UPDATE": "update",
    "SET": "set",
    "DELETE": "delete",
    "CREATE": "create",
    "TABLE": "table",
    "DROP": "drop",
    "ALL": "*",
}

# Сообщения об ошибках
ERROR_MESSAGES = {
    "table_exists": 'Таблица "{table}" уже существует.',
    "table_not_exists": 'Таблица "{table}" не существует.',
    "invalid_type": "Неподдерживаемый тип данных: {type}. Доступные типы: {supported}",
    "invalid_column": "Некорректный формат столбца: {column}",
    "invalid_command": "Некорректная команда",
    "syntax_error": "Синтаксическая ошибка в команде",
    "value_count_mismatch": "Количество значений не соответствует количеству столбцов",
}

# Разделители
COLUMN_SEPARATOR = ":"
VALUE_SEPARATOR = "="
WHERE_SEPARATOR = "="
