import json

from errors import AsmError
from isa import BY_NAME, field_limit

OP_KEY = "op"
COMMENT_KEY = "comment"


def read_source(path):
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except OSError as err:
        raise AsmError(f"Ошибка: не удалось открыть {path}") from err
    except json.JSONDecodeError as err:
        raise AsmError(
            f"Ошибка: {path} не JSON (строка {err.lineno}): {err.msg}"
        ) from err


def check_value(number, key, value, start, end):
    if isinstance(value, bool) or not isinstance(value, int):
        raise AsmError(
            f"Ошибка: команда {number}: поле {key} должно быть целым числом")
    limit = field_limit(start, end)
    if not 0 <= value < limit:
        raise AsmError(
            f"Ошибка: команда {number}: поле {key}={value} не помещается "
            f"в {end - start + 1} бит (0..{limit - 1})")


def translate_command(number, item):
    if not isinstance(item, dict):
        raise AsmError(f"Ошибка: команда {number} должна быть объектом")
    name = item.get(OP_KEY)
    if name not in BY_NAME:
        raise AsmError(f"Ошибка: команда {number}: неизвестная операция "
                       f"{name!r}, есть: {', '.join(BY_NAME)}")
    spec = BY_NAME[name]
    extra = set(item) - set(spec.keys()) - {OP_KEY, COMMENT_KEY}
    if extra:
        raise AsmError(f"Ошибка: команда {number}: лишние поля "
                       f"{', '.join(sorted(extra))}")
    fields = {"A": spec.opcode}
    for letter, key, start, end in spec.fields:
        if key not in item:
            raise AsmError(f"Ошибка: команда {number}: нет поля {key}")
        check_value(number, key, item[key], start, end)
        fields[letter] = item[key]
    return fields


def translate(program):
    if not isinstance(program, list):
        raise AsmError("Ошибка: программа должна быть JSON-списком команд")
    return [translate_command(number, item)
            for number, item in enumerate(program, start=1)]


def format_fields(fields):
    return ", ".join(f"{letter}={value}" for letter, value in fields.items())
