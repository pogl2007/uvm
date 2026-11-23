import argparse
import sys

from assembler import (format_bytes, read_source, to_machine_code, translate,
                       write_binary)
from errors import AsmError, VmError
from vm import Machine, dump_xml, parse_range, read_binary, save_dump

EXIT_OK = 0
EXIT_ERROR = 1


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Ассемблер и интерпретатор УВМ")
    commands = parser.add_subparsers(dest="command", required=True)
    asm = commands.add_parser("asm", help="ассемблировать программу")
    asm.add_argument("source", help="файл программы на ассемблере (JSON)")
    asm.add_argument("output", help="двоичный файл-результат")
    asm.add_argument("--test", action="store_true",
                     help="режим тестирования")
    run = commands.add_parser("run", help="выполнить программу")
    run.add_argument("binary", help="двоичный файл с программой")
    run.add_argument("dump", help="файл для дампа памяти (XML)")
    run.add_argument("--range", required=True,
                     help="диапазон адресов дампа, например 200-219")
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


def interpret(args):
    start, end = parse_range(args.range)
    machine = Machine()
    machine.load_program(read_binary(args.binary))
    machine.run()
    text = dump_xml(machine, start, end)
    save_dump(args.dump, text)
    print(text)
    print(f"Выполнено команд: {machine.steps}, дамп {start}-{end} "
          f"сохранён в {args.dump}")


def main(argv=None):
    args = parse_args(argv)
    action = assemble if args.command == "asm" else interpret
    try:
        action(args)
    except (AsmError, VmError) as err:
        print(err)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
