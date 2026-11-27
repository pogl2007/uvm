import json

import pytest

from assembler import to_machine_code, translate
from vm import WORD_BITS, WORD_MASK, Machine

LENGTH = 10
X_START = 400
S_START = 410
Y_START = 420
TASKS = ["programs/task1.json", "programs/task2.json", "programs/task3.json"]
TASK1_RESULT = [2147483648, 1, 2147483649, 2, 2147483650, 3, 2147483651, 4,
                2147483652, 5]


def run_task(path):
    with open(path, encoding="utf-8") as file:
        program = json.load(file)
    machine = Machine()
    machine.load_program(b"".join(to_machine_code(translate(program))))
    machine.run()
    return machine


def expected(value, shift):
    shift %= WORD_BITS
    text = format(value, f"0{WORD_BITS}b")
    rotated = text[-shift:] + text[:-shift] if shift else text
    return int(rotated, 2) & WORD_MASK


@pytest.mark.parametrize("path", TASKS)
def test_vectors(path):
    memory = run_task(path).memory
    xs = memory[X_START:X_START + LENGTH]
    shifts = memory[S_START:S_START + LENGTH]
    result = memory[Y_START:Y_START + LENGTH]
    assert result == [expected(x, s) for x, s in zip(xs, shifts)]


def test_task1_values():
    memory = run_task(TASKS[0]).memory
    assert memory[Y_START:Y_START + LENGTH] == TASK1_RESULT


def test_tasks_use_different_data():
    vectors = {tuple(run_task(path).memory[X_START:Y_START])
               for path in TASKS}
    assert len(vectors) == len(TASKS)
