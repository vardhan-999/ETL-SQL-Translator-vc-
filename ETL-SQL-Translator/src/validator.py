from typing import Tuple, List
import sqlglot


def validate_sql(sql: str, dialect: str) -> Tuple[bool, List[str]]:
    errors = []
    try:
        # Attempt to parse with the target dialect
        sqlglot.parse(sql, read=dialect)
        # Optionally try transpile back to check round-trip
        return True, errors
    except Exception as e:
        errors.append(str(e))
        return False, errors


def detect_unsupported_functions(sql: str) -> List[str]:
    unsupported = []
    # crude checks
    if "find_in_set(" in sql.lower():
        unsupported.append("FIND_IN_SET")
    if "group_concat(" in sql.lower():
        unsupported.append("GROUP_CONCAT")
    return unsupported
