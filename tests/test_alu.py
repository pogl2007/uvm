import json

import pytest

from assembler import to_machine_code, translate
from errors import VmError
from vm import WORD_BITS, WORD_MASK, Machine, rotate_right

SMALL_MEMORY = 64
BASE = 40
SHIFTS = 44
SOURCE = 50
TARGET = 55
TOP_BIT = 1 << (WORD_BITS - 1)
PATTERN = 0xABCDEF
HIGH_NIBBLE = 0xF0
LOW_NIBBLE = 0x0F
NIBBLE_SHIFT = 4
RESULTS_START = 330
ROR_EXPECTED = [2147483648, 1342181940, 15, 12345, 15, 4294451199]


@pytest.mark.parametrize("value, shift, result", [
    (1, 1, TOP_BIT),
    (0x12345, 4, 0x50001234),
    (0xF0, 4, 0x0F),
    (0x3039, 0, 0x3039),
    (0xF0, WORD_BITS + 4, 0x0F),
    (WORD_MASK, 7, WORD_MASK),
])
def test_rotate_right(value, shift, result):
    assert rotate_right(value, shift) == result


def test_rotate_full_circle():
    assert rotate_right(PATTERN, WORD_BITS) == PATTERN


def run(program):
    machine = Machine(SMALL_MEMORY)
    machine.load_program(b"".join(to_machine_code(translate(program))))
    machine.run()
    return machine


def ror_program(value, shift, offset):
    return [
        {"op": "load", "const": SHIFTS, "to": BASE},
        {"op": "load", "const": shift, "to": SHIFTS + offset},
        {"op": "load", "const": value, "to": SOURCE},
        {"op": "ror", "offset": offset, "to": TARGET, "base": BASE,
         "src": SOURCE},
    ]


def test_ror_command():
    machine = run(ror_program(1, 1, 0))
    assert machine.memory[TARGET] == TOP_BIT


def test_ror_uses_offset():
    offset = 3
    machine = run(ror_program(HIGH_NIBBLE, NIBBLE_SHIFT, offset))
    assert machine.memory[TARGET] == LOW_NIBBLE


def test_ror_shift_address_out_of_memory():
    program = ror_program(1, 1, 0)
    program[0]["const"] = SMALL_MEMORY
    with pytest.raises(VmError, match="вне памяти"):
        run(program)


def test_ror_program():
    with open("programs/ror.json", encoding="utf-8") as file:
        program = json.load(file)
    machine = Machine()
    machine.load_program(b"".join(to_machine_code(translate(program))))
    machine.run()
    end = RESULTS_START + len(ROR_EXPECTED)
    assert machine.memory[RESULTS_START:end] == ROR_EXPECTED
