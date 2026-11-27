import os
import xml.etree.ElementTree as element_tree

from errors import VmError
from isa import BY_OPCODE, LOAD, OPCODE_MASK, READ, ROR, WRITE, decode_fields

MEMORY_SIZE = 1 << 16
WORD_BITS = 32
WORD_MASK = (1 << WORD_BITS) - 1


def rotate_right(value, shift):
    shift %= WORD_BITS
    value &= WORD_MASK
    return ((value >> shift) | (value << (WORD_BITS - shift))) & WORD_MASK


class Machine:

    def __init__(self, size=MEMORY_SIZE):
        self.memory = [0] * size
        self.code_size = 0
        self.pc = 0
        self.steps = 0
        self.handlers = {
            LOAD.opcode: self.do_load,
            READ.opcode: self.do_read,
            WRITE.opcode: self.do_write,
            ROR.opcode: self.do_ror,
        }

    def load_program(self, data):
        if len(data) > len(self.memory):
            raise VmError("Ошибка: программа не помещается в память")
        self.memory[:len(data)] = list(data)
        self.code_size = len(data)

    def check_address(self, address):
        if not 0 <= address < len(self.memory):
            raise VmError(f"Ошибка: адрес {address} вне памяти "
                          f"(0..{len(self.memory) - 1}), команда по "
                          f"адресу {self.pc}")

    def read(self, address):
        self.check_address(address)
        return self.memory[address]

    def write(self, address, value):
        self.check_address(address)
        self.memory[address] = value

    def fetch(self):
        opcode = self.memory[self.pc] & OPCODE_MASK
        if opcode not in BY_OPCODE:
            raise VmError(f"Ошибка: неизвестный код операции {opcode} "
                          f"по адресу {self.pc}")
        spec = BY_OPCODE[opcode]
        end = self.pc + spec.size
        if end > self.code_size:
            raise VmError(f"Ошибка: команда по адресу {self.pc} обрезана")
        try:
            data = bytes(self.memory[self.pc:end])
        except ValueError as err:
            raise VmError(f"Ошибка: по адресу {self.pc} не машинный код"
                          ) from err
        return spec, decode_fields(spec, data)

    def run(self):
        while self.pc < self.code_size:
            spec, fields = self.fetch()
            self.handlers[spec.opcode](fields)
            self.pc += spec.size
            self.steps += 1

    def do_load(self, fields):
        self.write(fields["C"], fields["B"])

    def do_read(self, fields):
        self.write(fields["B"], self.read(self.read(fields["C"])))

    def do_write(self, fields):
        self.write(fields["C"], self.read(fields["B"]))

    def do_ror(self, fields):
        value = self.read(fields["E"])
        shift = self.read(self.read(fields["D"]) + fields["B"])
        self.write(fields["C"], rotate_right(value, shift))


def read_binary(path):
    try:
        with open(path, "rb") as file:
            return file.read()
    except OSError as err:
        raise VmError(f"Ошибка: не удалось открыть {path}") from err


def parse_range(text):
    first, dash, last = text.partition("-")
    if not dash or not first.isdigit() or not last.isdigit():
        raise VmError(f"Ошибка: диапазон должен быть вида 100-120: {text}")
    start, end = int(first), int(last)
    if start > end:
        raise VmError(f"Ошибка: начало диапазона больше конца: {text}")
    return start, end


def dump_xml(machine, start, end):
    machine.check_address(end)
    root = element_tree.Element("memory", start=str(start), end=str(end))
    for address in range(start, end + 1):
        cell = element_tree.SubElement(root, "cell", address=str(address))
        cell.text = str(machine.memory[address])
    element_tree.indent(root)
    return element_tree.tostring(root, encoding="unicode")


def save_dump(path, text):
    folder = os.path.dirname(path)
    try:
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(text + "\n")
    except OSError as err:
        raise VmError(f"Ошибка: не удалось записать {path}") from err
