import argparse
import sys
from pathlib import Path
from pprint import pformat

from lexer import LexError
from parser import ParseError, parse


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('source', type=Path)
    try:
        print(pformat(parse(cli.parse_args().source.read_text(encoding='utf-8-sig')), width=76))
    except (OSError, UnicodeError, LexError, ParseError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
