OPCODE_MASK = 0b11111


class CommandSpec:

    def __init__(self, name, opcode, size, fields):
        self.name = name
        self.opcode = opcode
        self.size = size
        self.fields = fields

    def keys(self):
        return [key for _, key, _, _ in self.fields]


LOAD = CommandSpec("load", 6, 8, [
    ("B", "const", 5, 30),
    ("C", "to", 31, 61),
])
READ = CommandSpec("read", 21, 9, [
    ("B", "to", 5, 35),
    ("C", "ptr", 36, 66),
])
WRITE = CommandSpec("write", 2, 9, [
    ("B", "from", 5, 35),
    ("C", "to", 36, 66),
])
ROR = CommandSpec("ror", 15, 14, [
    ("B", "offset", 5, 12),
    ("C", "to", 13, 43),
    ("D", "base", 44, 74),
    ("E", "src", 75, 105),
])

BY_NAME = {spec.name: spec for spec in (LOAD, READ, WRITE, ROR)}
BY_OPCODE = {spec.opcode: spec for spec in BY_NAME.values()}


def field_limit(start, end):
    return 1 << (end - start + 1)


def decode_fields(spec, data):
    word = int.from_bytes(data, "little")
    fields = {"A": word & OPCODE_MASK}
    for letter, _, start, end in spec.fields:
        fields[letter] = (word >> start) & (field_limit(start, end) - 1)
    return fields
