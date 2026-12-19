import re

from ast_nodes import Assign, BinOp, Block, Declaration, If, Number, Print, Program, Return, Text, UnaryOp, Variable, While
from lexer import tokenize


LEVELS = (
    {'||'}, {'&&'}, {'==', '!=', '<', '>', '<=', '>='}, {'+', '-'}, {'*', '/', '%'},
)
TYPES = {'целое', 'цел', 'вещ', 'вещественное', 'строка'}
ESCAPES = {'n': '\n', 't': '\t', '"': '"', '\\': '\\'}


class ParseError(ValueError):
    def __init__(self, token, expected):
        actual = 'конец файла' if token.type == 'EOF' else repr(token.value)
        super().__init__(f'ParseError [{token.line}:{token.col}]: ожидалось {expected}, получено {actual}')
        self.line = token.line
        self.col = token.col


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.index = 0

    def current(self):
        return self.tokens[self.index]

    def take(self):
        token = self.current()
        if token.type != 'EOF':
            self.index += 1
        return token

    def match(self, value):
        if self.current().value != value:
            return False
        self.take()
        return True

    def expect(self, value):
        if not self.match(value):
            raise ParseError(self.current(), value)

    def name(self):
        token = self.current()
        if token.type != 'ID':
            raise ParseError(token, 'имя')
        return self.take().value

    def program(self):
        self.expect('программа')
        name, body = self.name(), self.block()
        self.expect('конец')
        if self.current().type != 'EOF':
            raise ParseError(self.current(), 'конец файла')
        return Program(name, body)

    def block(self):
        self.expect('{')
        body = []
        while not self.match('}'):
            if self.current().type == 'EOF':
                raise ParseError(self.current(), '}')
            body.append(self.statement())
        return body

    def statement(self):
        if self.match('если'):
            condition, then = self.expression(), self.block()
            return If(condition, then, self.block() if self.match('иначе') else [])
        if self.match('пока'):
            return While(self.expression(), self.block())
        if self.match('печать'):
            values = []
            if self.match('('):
                values.append(self.expression())
                while self.match(','):
                    values.append(self.expression())
                self.expect(')')
            self.expect(';')
            return Print(values)
        if self.match('возврат'):
            if self.match(';'):
                return Return()
            value = self.expression()
            self.expect(';')
            return Return(value)
        if self.current().value == '{':
            return Block(self.block())
        name = self.name()
        if self.match(':'):
            if self.current().value not in TYPES:
                raise ParseError(self.current(), 'тип')
            type_name = self.take().value
            value = self.expression() if self.match('=') else None
            self.expect(';')
            return Declaration(name, type_name, value)
        if self.current().value not in {'=', '+=', '-='}:
            raise ParseError(self.current(), '=, += или -=')
        operator, value = self.take().value, self.expression()
        self.expect(';')
        return Assign(name, operator, value)

    def expression(self, level=0):
        if level == len(LEVELS):
            return self.unary()
        left = self.expression(level + 1)
        while self.current().value in LEVELS[level]:
            operator = self.take().value
            left = BinOp(operator, left, self.expression(level + 1))
        return left

    def unary(self):
        if self.current().value in {'!', '-', '+'}:
            return UnaryOp(self.take().value, self.unary())
        if self.match('('):
            value = self.expression()
            self.expect(')')
            return value
        token = self.current()
        if token.type in {'INT', 'HEX', 'BIN', 'FLOAT'}:
            self.take()
            kind = token.type
            value = float(token.value) if kind == 'FLOAT' else int(token.value, {'INT': 10, 'HEX': 16, 'BIN': 2}[kind])
            return Number(value)
        if token.type == 'STR':
            return Text(re.sub(r'\\(.)', lambda match: ESCAPES[match[1]], self.take().value[1:-1]))
        if token.type == 'ID':
            return Variable(self.take().value)
        if token.value in {'истина', 'ложь'}:
            return Number(int(self.take().value == 'истина'))
        raise ParseError(token, 'выражение')


def parse(source):
    return Parser(tokenize(source)).program()
