import argparse
import sys

from assembler import (format_bytes, read_source, to_machine_code, translate,
                       write_binary)
from errors import AsmError

EXIT_OK = 0
EXIT_ERROR = 1


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Ассемблер УВМ")
    commands = parser.add_subparsers(dest="command", required=True)
    asm = commands.add_parser("asm", help="ассемблировать программу")
    asm.add_argument("source", help="файл программы на ассемблере (JSON)")
    asm.add_argument("output", help="двоичный файл-результат")
    asm.add_argument("--test", action="store_true",
                     help="режим тестирования")
    return parser.parse_args(argv)


def assemble(args):
    program = translate(read_source(args.source))
    commands = to_machine_code(program)
    data = b"".join(commands)
    write_binary(args.output, data)
    if args.test:
        for command in commands:
            print(format_bytes(command))
    print(f"Команд: {len(program)}, размер {args.output}: {len(data)} байт")


def main(argv=None):
    args = parse_args(argv)
    try:
        assemble(args)
    except AsmError as err:
        print(err)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
