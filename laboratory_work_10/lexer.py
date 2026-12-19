from string import ascii_letters, digits, hexdigits

from tokens import Token


KEYWORDS = set('если иначе пока возврат функция истина ложь программа'.split())
OPERATORS = set('== != <= >= += -= && || ++'.split())
SINGLE = set('+-*/%=<>!')
SEPARATORS = set('(){}[],;.:')
ESCAPES = {'n', 't', '"', '\\'}
LETTERS = set(ascii_letters + '_')
NAME_CHARS = LETTERS | set(digits)
DIGITS = set(digits)


class LexError(ValueError):
    def __init__(self, message, line, col):
        super().__init__(f'{line}:{col}: {message}')
        self.line = line
        self.col = col


class Lexer:
    def __init__(self, source):
        self.source = source.replace('\r\n', '\n').replace('\r', '\n')
        self.pos = 0
        self.line = 1
        self.col = 1

    def peek(self):
        return self.source[self.pos:self.pos + 1]

    def pair(self):
        return self.source[self.pos:self.pos + 2]

    def advance(self, count=1):
        for _ in range(count):
            if self.peek() == '\n':
                self.line += 1
                self.col = 1
            else:
                self.col += 1
            self.pos += 1

    def skip_block_comment(self):
        line, col = self.line, self.col
        depth = 1
        self.advance(2)
        while depth and self.peek():
            pair = self.pair()
            if pair == '/*':
                depth += 1
                self.advance(2)
            elif pair == '*/':
                depth -= 1
                self.advance(2)
            else:
                self.advance()
        if depth:
            raise LexError('незакрытый блочный комментарий', line, col)

    def take_while(self, alphabet):
        while self.peek() in alphabet:
            self.advance()

    def read_number(self):
        prefix = self.pair().lower()
        if prefix in {'0x', '0b'}:
            self.advance(2)
            alphabet = set(hexdigits if prefix == '0x' else '01')
            if self.peek() not in alphabet:
                raise LexError(f'ожидается цифра после {prefix}', self.line, self.col)
            self.take_while(alphabet)
            if self.peek() in NAME_CHARS:
                raise LexError('недопустимый символ в числе', self.line, self.col)
            return 'HEX' if prefix == '0x' else 'BIN'
        kind = 'INT'
        self.take_while(DIGITS)
        if self.peek() == '.' and self.source[self.pos + 1:self.pos + 2] in DIGITS:
            kind = 'FLOAT'
            self.advance()
            self.take_while(DIGITS)
        if self.peek() in {'e', 'E'}:
            kind = 'FLOAT'
            self.advance()
            if self.peek() in {'+', '-'}:
                self.advance()
            if self.peek() not in DIGITS:
                raise LexError('ожидается цифра в экспоненте', self.line, self.col)
            self.take_while(DIGITS)
        return kind

    def read_string(self):
        line, col = self.line, self.col
        self.advance()
        while self.peek() not in {'', '\n', '"'}:
            if self.peek() == '\\':
                escape_col = self.col
                self.advance()
                if self.peek() not in ESCAPES:
                    raise LexError('неизвестная escape-последовательность', self.line, escape_col)
            self.advance()
        if self.peek() != '"':
            raise LexError('незакрытый строковый литерал', line, col)
        self.advance()

    def tokenize(self):
        tokens = []
        while char := self.peek():
            start, line, col = self.pos, self.line, self.col
            pair = self.pair()
            if char.isspace():
                self.advance()
                continue
            if pair == '//':
                while self.peek() not in {'', '\n'}:
                    self.advance()
                continue
            if pair == '/*':
                self.skip_block_comment()
                continue
            if char in DIGITS or (char == '.' and pair[1:] in DIGITS):
                kind = self.read_number()
            elif char in LETTERS or char.isalpha():
                while (current := self.peek()) in NAME_CHARS or current.isalpha():
                    self.advance()
                word = self.source[start:self.pos]
                kind = 'END' if word == 'конец' else 'KW' if word in KEYWORDS else 'ID'
                if kind == 'ID' and not all(c in NAME_CHARS for c in word):
                    raise LexError(f'недопустимый идентификатор {word!r}', line, col)
            elif char == '"':
                self.read_string()
                kind = 'STR'
            elif pair in OPERATORS:
                self.advance(2)
                kind = 'OP'
            elif char in SINGLE or char in SEPARATORS:
                self.advance()
                kind = 'OP' if char in SINGLE else 'SEP'
            else:
                raise LexError(f'недопустимый символ {char!r}', line, col)
            tokens.append(Token(kind, self.source[start:self.pos], line, col))
        tokens.append(Token('EOF', '', self.line, self.col))
        return tokens
