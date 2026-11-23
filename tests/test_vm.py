import json

import pytest

from assembler import to_machine_code, translate
from errors import VmError
from main import EXIT_ERROR, EXIT_OK, main
from vm import Machine, dump_xml, parse_range, read_binary, save_dump

SMALL_MEMORY = 64
ONE_COMMAND = 1
VALUE = 42
OTHER = 7
SOURCE = 40
TARGET = 50
POINTER = 60
RANGE_START = 10
RANGE_END = 20
COPY_VALUES = [7, 42, 100, 255, 1024, 3, 99999, 0, 65535, 12345678]
COPY_SOURCE = 200
COPY_TARGET = 210


def binary(program):
    return b"".join(to_machine_code(translate(program)))


def binary_from_json(path):
    with open(path, encoding="utf-8") as file:
        return binary(json.load(file))


def run(program, size=SMALL_MEMORY):
    machine = Machine(size)
    machine.load_program(binary(program))
    machine.run()
    return machine


def test_load():
    machine = run([{"op": "load", "const": VALUE, "to": TARGET}])
    assert machine.memory[TARGET] == VALUE
    assert machine.steps == ONE_COMMAND


def test_write_copies_value():
    machine = run([
        {"op": "load", "const": VALUE, "to": SOURCE},
        {"op": "write", "from": SOURCE, "to": TARGET},
    ])
    assert machine.memory[TARGET] == VALUE


def test_read_through_pointer():
    machine = run([
        {"op": "load", "const": VALUE, "to": SOURCE},
        {"op": "load", "const": SOURCE, "to": POINTER},
        {"op": "read", "to": TARGET, "ptr": POINTER},
    ])
    assert machine.memory[TARGET] == VALUE


def test_code_and_data_share_memory():
    data = binary([{"op": "load", "const": OTHER, "to": TARGET}])
    machine = Machine(SMALL_MEMORY)
    machine.load_program(data)
    assert machine.memory[:len(data)] == list(data)


def test_address_out_of_memory():
    with pytest.raises(VmError, match="вне памяти"):
        run([{"op": "load", "const": VALUE, "to": SMALL_MEMORY}])


def test_unknown_opcode():
    machine = Machine(SMALL_MEMORY)
    machine.load_program(bytes([0x1F]))
    with pytest.raises(VmError, match="неизвестный код"):
        machine.run()


def test_cut_command():
    machine = Machine(SMALL_MEMORY)
    machine.load_program(binary([{"op": "load", "const": 1, "to": 1}])[:-1])
    with pytest.raises(VmError, match="обрезана"):
        machine.run()


def test_program_too_big():
    with pytest.raises(VmError, match="не помещается"):
        Machine(SMALL_MEMORY).load_program(bytes(SMALL_MEMORY + 1))


def test_copy_program():
    machine = Machine()
    machine.load_program(binary_from_json("programs/copy.json"))
    machine.run()
    end = COPY_TARGET + len(COPY_VALUES)
    assert machine.memory[COPY_TARGET:end] == COPY_VALUES
    assert machine.memory[COPY_SOURCE:COPY_TARGET] == COPY_VALUES


@pytest.mark.parametrize("text, expected", [
    ("10-20", (RANGE_START, RANGE_END)),
    ("10-10", (RANGE_START, RANGE_START)),
])
def test_parse_range(text, expected):
    assert parse_range(text) == expected


@pytest.mark.parametrize("text", ["10", "a-b", "20-10", "-5", "1-2-3"])
def test_bad_range(text):
    with pytest.raises(VmError):
        parse_range(text)


def test_dump_xml():
    machine = run([{"op": "load", "const": VALUE, "to": RANGE_START}])
    text = dump_xml(machine, RANGE_START, RANGE_START + 1)
    assert text.splitlines() == [
        f'<memory start="{RANGE_START}" end="{RANGE_START + 1}">',
        f'  <cell address="{RANGE_START}">{VALUE}</cell>',
        f'  <cell address="{RANGE_START + 1}">0</cell>',
        "</memory>",
    ]


def test_dump_out_of_memory():
    with pytest.raises(VmError, match="вне памяти"):
        dump_xml(Machine(SMALL_MEMORY), RANGE_START, SMALL_MEMORY)


def test_files(tmp_path):
    with pytest.raises(VmError, match="не удалось открыть"):
        read_binary(str(tmp_path / "nope.bin"))
    with pytest.raises(VmError, match="не удалось записать"):
        save_dump(str(tmp_path), "<memory/>")


def test_main_run(tmp_path, capsys):
    program = tmp_path / "copy.bin"
    dump = tmp_path / "dump.xml"
    assert main(["asm", "programs/copy.json", str(program)]) == EXIT_OK
    code = main(["run", str(program), str(dump), "--range",
                 f"{COPY_TARGET}-{COPY_TARGET + 1}"])
    assert code == EXIT_OK
    assert f'<cell address="{COPY_TARGET}">{COPY_VALUES[0]}</cell>' in (
        dump.read_text(encoding="utf-8"))
    assert "Выполнено команд" in capsys.readouterr().out


def test_main_run_error(tmp_path, capsys):
    code = main(["run", str(tmp_path / "nope.bin"), str(tmp_path / "d.xml"),
                 "--range", "1-2"])
    assert code == EXIT_ERROR
    assert "не удалось открыть" in capsys.readouterr().out
