import argparse
import sys
from pathlib import Path

from lexer import LexError, Lexer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    try:
        tokens = Lexer(args.source.read_text(encoding='utf-8-sig')).tokenize()
    except (OSError, UnicodeError, LexError) as error:
        print(error, file=sys.stderr)
        return 1
    print(f'{"Тип":<7} {"Лексема":<28} {"Строка":>6} {"Столбец":>7}')
    for token in tokens:
        print(f'{token.type:<7} {token.value!r:<28} {token.line:>6} {token.col:>7}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
