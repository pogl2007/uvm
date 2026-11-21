import json
import os

from errors import AsmError
from isa import BY_NAME, BY_OPCODE, field_limit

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


def encode(fields):
    spec = BY_OPCODE[fields["A"]]
    word = spec.opcode
    for letter, _, start, _ in spec.fields:
        word |= fields[letter] << start
    return word.to_bytes(spec.size, "little")


def to_machine_code(program):
    return [encode(fields) for fields in program]


def format_bytes(data):
    return ", ".join(f"0x{byte:02X}" for byte in data)


def write_binary(path, data):
    folder = os.path.dirname(path)
    try:
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(path, "wb") as file:
            file.write(data)
    except OSError as err:
        raise AsmError(f"Ошибка: не удалось записать {path}") from err
