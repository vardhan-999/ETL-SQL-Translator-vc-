from pathlib import Path
from src.sql_reader import read_sql_file, detect_source_dialect
from src.sql_translator import translate_sql
from src.validator import validate_sql

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "input_sql"


def test_read_and_detect():
    p = DATA_DIR / "employee_mysql.sql"
    txt = read_sql_file(p)
    assert "CREATE TABLE" in txt
    d = detect_source_dialect(txt)
    assert d in ("mysql", "postgres", "sqlite")


def test_translate_and_validate():
    p = DATA_DIR / "employee_mysql.sql"
    txt = read_sql_file(p)
    translated, warnings = translate_sql(txt, "mysql", "postgres")
    assert translated
    valid, errors = validate_sql(translated, "postgres")
    assert isinstance(valid, bool)
