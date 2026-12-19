from pathlib import Path

from lexer import LexError, Lexer


VALID = (
    ('01_program.src', 'KW ID SEP SEP END'),
    ('02_identifiers.src', 'ID ID'),
    ('03_integers.src', 'INT INT'),
    ('04_bases.src', 'HEX BIN'),
    ('05_floats.src', 'FLOAT FLOAT FLOAT FLOAT'),
    ('06_string.src', 'STR'),
    ('07_operators.src', 'OP OP OP OP OP OP'),
    ('08_separators.src', 'SEP SEP SEP SEP SEP SEP SEP SEP SEP SEP'),
    ('09_comments.src', 'ID ID'),
    ('10_nested_comments.src', 'ID ID'),
)

INVALID = (
    ('11_unclosed_comment.src', 1, 1, 'незакрытый блочный комментарий'),
    ('12_split_closer.src', 1, 1, 'незакрытый блочный комментарий'),
    ('13_bad_binary.src', 1, 5, 'недопустимый символ в числе'),
    ('14_bad_exponent.src', 1, 4, 'ожидается цифра в экспоненте'),
    ('15_bad_escape.src', 1, 3, 'неизвестная escape-последовательность'),
)


def read_example(filename):
    return (Path(__file__).with_name('tests') / filename).read_text(encoding='utf-8')


def run_tests():
    results = []
    for filename, expected in VALID:
        source = read_example(filename)
        tokens = Lexer(source).tokenize()
        assert ' '.join(token.type for token in tokens) == expected + ' EOF'
        results.append((source, tokens))
    for filename, line, col, message in INVALID:
        source = read_example(filename)
        try:
            Lexer(source).tokenize()
        except LexError as error:
            assert (error.line, error.col, str(error)) == (line, col, f'{line}:{col}: {message}')
            results.append((source, str(error)))
        else:
            raise AssertionError(source)
    extra_source = read_example('16_extra_closer.src')
    extra = Lexer(extra_source).tokenize()
    assert [(token.type, token.value, token.col) for token in extra] == [('OP', '*', 1), ('OP', '/', 2), ('EOF', '', 3)]
    assert Lexer(read_example('17_comment_lines.src')).tokenize()[1].line == 3
    return results + [(extra_source, extra)]


if __name__ == '__main__':
    for source, result in run_tests():
        print(repr(source), result)
