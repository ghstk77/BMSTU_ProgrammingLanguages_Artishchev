from pathlib import Path
from pprint import pformat

from ast_nodes import Assign, BinOp, Block, Declaration, If, Number, Print, Program, Return, Text, UnaryOp, Variable, While
from lexer import LexError
from parser import ParseError, parse


def body(source):
    return parse(f'программа Т {{ {source} }} конец').body


def check_error(source, error_type, line, col, hint):
    try:
        parse(source)
    except error_type as error:
        assert (error.line, error.col) == (line, col) and hint in str(error)
    else:
        raise AssertionError(source)


def run_checks():
    assert parse('программа Т {} конец') == Program('Т', [])
    assert body('x : целое = 2; y : строка; {}') == [Declaration('x', 'целое', Number(2)), Declaration('y', 'строка'), Block([])]
    assert body('печать(3.14, 0x1f, 0b1010, 1e-5);') == [Print([Number(3.14), Number(31), Number(10), Number(1e-5)])]
    assert body('s = 2 + x * 3;')[0].value == BinOp('+', Number(2), BinOp('*', Variable('x'), Number(3)))
    assert body('s = 1 - 2 - 3;')[0].value == BinOp('-', BinOp('-', Number(1), Number(2)), Number(3))
    assert body('s = (2 + 3) * 4;')[0].value == BinOp('*', BinOp('+', Number(2), Number(3)), Number(4))
    assert body('s = -x + !y;')[0].value == BinOp('+', UnaryOp('-', Variable('x')), UnaryOp('!', Variable('y')))
    assert body('если x != 3 && y > 0 || 1 == 2 { печать; }')[0].condition == BinOp('||', BinOp('&&', BinOp('!=', Variable('x'), Number(3)), BinOp('>', Variable('y'), Number(0))), BinOp('==', Number(1), Number(2)))
    assert body('если x { печать(x); } иначе { печать("много"); }') == [If(Variable('x'), [Print([Variable('x')])], [Print([Text('много')])])]
    assert body('пока i < 5 { i += 1; }') == [While(BinOp('<', Variable('i'), Number(5)), [Assign('i', '+=', Number(1))])]
    assert body('печать; печать(x);') == [Print([]), Print([Variable('x')])]
    assert body('возврат x * 2; возврат;') == [Return(BinOp('*', Variable('x'), Number(2))), Return()]
    assert body('x += 1; x -= 2;') == [Assign('x', '+=', Number(1)), Assign('x', '-=', Number(2))]
    assert body(r'печать("привет\n");') == [Print([Text('привет\n')])]
    check_error('программа Т {\n  $\n} конец', LexError, 2, 3, 'символ')
    check_error('программа Т {\n  печать("текст\n} конец', LexError, 2, 10, 'незакрытый')
    check_error('программа Т {\n  печать("а\\q");\n} конец', LexError, 2, 12, 'escape')
    check_error('программа Т {\n  x : целое = 2\n} конец', ParseError, 3, 1, 'ожидалось ;')


if __name__ == '__main__':
    run_checks()
    folder = Path(__file__).parent
    output = pformat(parse((folder / 'example.src').read_text(encoding='utf-8')), width=76)
    assert output == (folder / 'expected.txt').read_text(encoding='utf-8').rstrip('\n')
    print('18/18 проверок. Дерево примера совпадает с эталоном.')
