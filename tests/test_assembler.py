import json

import pytest

from assembler import format_fields, read_source, translate
from errors import AsmError
from main import EXIT_ERROR, EXIT_OK, main

SPEC_PROGRAM = "programs/spec.json"
SPEC_FIELDS = [
    {"A": 6, "B": 627, "C": 423},
    {"A": 21, "B": 367, "C": 277},
    {"A": 2, "B": 586, "C": 802},
    {"A": 15, "B": 78, "C": 665, "D": 201, "E": 552},
]
SPEC_TEXT = [
    "A=6, B=627, C=423",
    "A=21, B=367, C=277",
    "A=2, B=586, C=802",
    "A=15, B=78, C=665, D=201, E=552",
]
MAX_CONST = 2 ** 26 - 1
MAX_ADDRESS = 2 ** 31 - 1
MAX_OFFSET = 2 ** 8 - 1


def test_spec_program_fields():
    assert translate(read_source(SPEC_PROGRAM)) == SPEC_FIELDS


def test_format_fields():
    assert [format_fields(item) for item in SPEC_FIELDS] == SPEC_TEXT


def test_limits_fit():
    program = [
        {"op": "load", "const": MAX_CONST, "to": MAX_ADDRESS},
        {"op": "ror", "offset": MAX_OFFSET, "to": 0, "base": 0, "src": 0},
    ]
    assert translate(program)[0]["B"] == MAX_CONST
    assert translate(program)[1]["B"] == MAX_OFFSET


def test_comment_is_ignored():
    program = [{"op": "write", "from": 1, "to": 2, "comment": "копия"}]
    assert translate(program) == [{"A": 2, "B": 1, "C": 2}]


@pytest.mark.parametrize("program, message", [
    ({"op": "load"}, "JSON-списком"),
    ([1], "должна быть объектом"),
    ([{"op": "jump"}], "неизвестная операция"),
    ([{"const": 1, "to": 2}], "неизвестная операция"),
    ([{"op": "load", "const": 1}], "нет поля to"),
    ([{"op": "load", "const": 1, "to": 2, "x": 3}], "лишние поля x"),
    ([{"op": "load", "const": MAX_CONST + 1, "to": 2}], "26 бит"),
    ([{"op": "read", "to": MAX_ADDRESS + 1, "ptr": 1}], "31 бит"),
    ([{"op": "ror", "offset": MAX_OFFSET + 1, "to": 1, "base": 1,
       "src": 1}], "8 бит"),
    ([{"op": "write", "from": -1, "to": 1}], "не помещается"),
    ([{"op": "write", "from": "1", "to": 1}], "целым числом"),
    ([{"op": "write", "from": True, "to": 1}], "целым числом"),
])
def test_bad_program(program, message):
    with pytest.raises(AsmError, match=message):
        translate(program)


def test_error_has_command_number():
    program = [{"op": "write", "from": 1, "to": 2}, {"op": "load"}]
    with pytest.raises(AsmError, match="команда 2"):
        translate(program)


def test_read_missing_file():
    with pytest.raises(AsmError, match="не удалось открыть"):
        read_source("no_such_program.json")


def test_read_bad_json(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("[{", encoding="utf-8")
    with pytest.raises(AsmError, match="не JSON"):
        read_source(str(path))


def test_main_test_mode(tmp_path, capsys):
    code = main(["asm", SPEC_PROGRAM, str(tmp_path / "out.bin"), "--test"])
    assert code == EXIT_OK
    out = capsys.readouterr().out.splitlines()
    assert out[:len(SPEC_TEXT)] == SPEC_TEXT


def test_main_error(tmp_path, capsys):
    path = tmp_path / "bad.json"
    path.write_text(json.dumps([{"op": "nop"}]), encoding="utf-8")
    assert main(["asm", str(path), str(tmp_path / "out.bin")]) == EXIT_ERROR
    assert "неизвестная операция" in capsys.readouterr().out
