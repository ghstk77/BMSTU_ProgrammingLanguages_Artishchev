import argparse
import sys
from pathlib import Path

from compiler import Compiler, parse_source
from disasm import disasm
from lexer import LexError
from parser import ParseError
from vm import run


def execute(source, listing):
    try:
        code = Compiler().compile(parse_source(source))
        if listing:
            print(disasm(code))
        run(code)
    except (LexError, ParseError, RuntimeError, ArithmeticError, TypeError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('source', nargs='?', type=Path)
    cli.add_argument('--disasm', action='store_true')
    args = cli.parse_args()
    if args.source:
        try:
            return execute(args.source.read_text(encoding='utf-8-sig'), args.disasm)
        except (OSError, UnicodeError) as error:
            print(error, file=sys.stderr)
            return 1
    while True:
        try:
            line = input('Бауманец> ')
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if line.strip():
            source = line if line.lstrip().startswith('программа ') else f'программа REPL {{ {line} }} конец'
            execute(source, args.disasm)


if __name__ == '__main__':
    raise SystemExit(main())
