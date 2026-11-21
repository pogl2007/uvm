import pytest

from assembler import (encode, format_bytes, read_source, to_machine_code,
                       translate, write_binary)
from errors import AsmError
from main import EXIT_OK, main

SPEC_PROGRAM = "programs/spec.json"
SPEC_BYTES = [
    bytes([0x66, 0x4E, 0x00, 0x80, 0xD3, 0x00, 0x00, 0x00]),
    bytes([0xF5, 0x2D, 0x00, 0x00, 0x50, 0x11, 0x00, 0x00, 0x00]),
    bytes([0x42, 0x49, 0x00, 0x00, 0x20, 0x32, 0x00, 0x00, 0x00]),
    bytes([0xCF, 0x29, 0x53, 0x00, 0x00, 0x90, 0x0C, 0x00, 0x00, 0x40,
           0x11, 0x00, 0x00, 0x00]),
]
SPEC_TEXT = [
    "0x66, 0x4E, 0x00, 0x80, 0xD3, 0x00, 0x00, 0x00",
    "0xF5, 0x2D, 0x00, 0x00, 0x50, 0x11, 0x00, 0x00, 0x00",
    "0x42, 0x49, 0x00, 0x00, 0x20, 0x32, 0x00, 0x00, 0x00",
    "0xCF, 0x29, 0x53, 0x00, 0x00, 0x90, 0x0C, 0x00, 0x00, 0x40, 0x11, "
    "0x00, 0x00, 0x00",
]
SPEC_SIZE = sum(len(command) for command in SPEC_BYTES)


def spec_program():
    return translate(read_source(SPEC_PROGRAM))


def test_spec_bytes():
    assert to_machine_code(spec_program()) == SPEC_BYTES


@pytest.mark.parametrize("index", range(len(SPEC_BYTES)))
def test_each_command(index):
    assert encode(spec_program()[index]) == SPEC_BYTES[index]


def test_format_bytes():
    assert [format_bytes(item) for item in SPEC_BYTES] == SPEC_TEXT


def test_write_binary(tmp_path):
    path = tmp_path / "sub" / "out.bin"
    write_binary(str(path), b"".join(SPEC_BYTES))
    assert path.read_bytes() == b"".join(SPEC_BYTES)


def test_write_binary_error(tmp_path):
    with pytest.raises(AsmError, match="не удалось записать"):
        write_binary(str(tmp_path), b"")


def test_main_writes_file(tmp_path, capsys):
    path = tmp_path / "spec.bin"
    assert main(["asm", SPEC_PROGRAM, str(path), "--test"]) == EXIT_OK
    out = capsys.readouterr().out.splitlines()
    assert out[:len(SPEC_TEXT)] == SPEC_TEXT
    assert f"{SPEC_SIZE} байт" in out[-1]
    assert path.read_bytes() == b"".join(SPEC_BYTES)


def test_main_without_test_mode(tmp_path, capsys):
    path = tmp_path / "spec.bin"
    main(["asm", SPEC_PROGRAM, str(path)])
    assert capsys.readouterr().out.splitlines() == [
        f"Команд: {len(SPEC_BYTES)}, размер {path}: {SPEC_SIZE} байт"]
