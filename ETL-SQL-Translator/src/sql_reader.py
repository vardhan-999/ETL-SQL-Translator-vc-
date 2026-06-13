from pathlib import Path
from typing import Tuple


def read_sql_file(path: Path) -> str:
    path = Path(path)
    return path.read_text(encoding="utf-8")


def detect_source_dialect(sql_text: str) -> str:
    t = sql_text.lower()
    if "auto_increment" in t or "`" in sql_text:
        return "mysql"
    if "serial" in t or "nextval" in t:
        return "postgres"
    if "varchar(" in t and "datetime" in t:
        return "mysql"
    # default fallback
    return "mysql"
