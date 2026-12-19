from lexer import LexError, Lexer


VALID = (
    ('программа name {} конец', 'KW ID SEP SEP END'),
    ('abc _v2', 'ID ID'),
    ('0 42', 'INT INT'),
    ('0xFE 0b101', 'HEX BIN'),
    ('3.14 .5 1e-5 2.5E+3', 'FLOAT FLOAT FLOAT FLOAT'),
    (r'"a\n\t\"\\"', 'STR'),
    ('+= ++ <= != && ||', 'OP OP OP OP OP OP'),
    ('( ) { } [ ] , ; . :', 'SEP SEP SEP SEP SEP SEP SEP SEP SEP SEP'),
    ('x /* a */ // b\n y', 'ID ID'),
    ('x /* a /* b /* c */ */ d */ y', 'ID ID'),
)

INVALID = (
    ('/* a /* b */', 1, 1, 'незакрытый блочный комментарий'),
    ('/* * /', 1, 1, 'незакрытый блочный комментарий'),
    ('0b102', 1, 5, 'недопустимый символ в числе'),
    ('1e+', 1, 4, 'ожидается цифра в экспоненте'),
    (r'"a\q"', 1, 3, 'неизвестная escape-последовательность'),
)


def run_tests():
    results = []
    for source, expected in VALID:
        tokens = Lexer(source).tokenize()
        assert ' '.join(token.type for token in tokens) == expected + ' EOF'
        results.append((source, tokens))
    for source, line, col, message in INVALID:
        try:
            Lexer(source).tokenize()
        except LexError as error:
            assert (error.line, error.col, str(error)) == (line, col, f'{line}:{col}: {message}')
            results.append((source, str(error)))
        else:
            raise AssertionError(source)
    extra = Lexer('*/').tokenize()
    assert [(token.type, token.value, token.col) for token in extra] == [('OP', '*', 1), ('OP', '/', 2), ('EOF', '', 3)]
    assert Lexer('x /* a\n /* b */\n */ y').tokenize()[1].line == 3
    return results + [('*/', extra)]


if __name__ == '__main__':
    for source, result in run_tests():
        print(repr(source), result)
