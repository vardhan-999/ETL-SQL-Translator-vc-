from typing import Tuple
import sqlglot


DIALECT_MAP = {
    "mysql": "mysql",
    "postgres": "postgres",
    "sqlite": "sqlite",
}


def translate_sql(sql: str, source: str, target: str) -> Tuple[str, list]:
    """Translate SQL from source dialect to target dialect using SQLGlot.
    Returns translated SQL and list of warnings (if any).
    """
    source_d = DIALECT_MAP.get(source.lower(), source.lower())
    target_d = DIALECT_MAP.get(target.lower(), target.lower())
    warnings = []
    try:
        translated_list = sqlglot.transpile(sql, read=source_d, write=target_d)
        translated = "\n".join(translated_list)
        return translated, warnings
    except Exception as e:
        raise
