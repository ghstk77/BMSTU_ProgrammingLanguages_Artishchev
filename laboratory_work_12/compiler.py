import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / 'laboratory_work_11'))

from ast_nodes import Assign, BinOp, Block, Declaration, If, Number, Print, Return, Text, UnaryOp, Variable, While
from lexer import tokenize
from parser import Parser


BINARY = {
    '+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV', '%': 'MOD',
    '==': 'EQ', '!=': 'NE', '<': 'LT', '<=': 'LE', '>': 'GT', '>=': 'GE',
}
LOGICAL_WORDS = {'and': '&&', 'or': '||', 'not': '!'}


def parse_source(source):
    tokens = [replace(token, type='OP', value=LOGICAL_WORDS[token.value])
              if token.type == 'ID' and token.value in LOGICAL_WORDS else token
              for token in tokenize(source)]
    return Parser(tokens).program()


@dataclass
class Instruction:
    op: str
    arg: int | None = None


class Compiler:
    def __init__(self):
        self.code = []
        self.consts = []
        self.const_indices = {}
        self.names = {}

    def emit(self, op, arg=None):
        self.code.append(Instruction(op, arg))
        return len(self.code) - 1

    def patch(self, jump):
        self.code[jump].arg = len(self.code)

    def load_constant(self, value):
        key = type(value), value
        if key not in self.const_indices:
            self.const_indices[key] = len(self.consts)
            self.consts.append(value)
        self.emit('LOAD_CONST', self.const_indices[key])

    def var_index(self, name):
        return self.names.setdefault(name, len(self.names))

    def compile_expr(self, node):
        match node:
            case Number(value) | Text(value):
                self.load_constant(value)
            case Variable(name):
                self.emit('LOAD_VAR', self.var_index(name))
            case UnaryOp(op, operand):
                self.compile_expr(operand)
                self.emit({'-': 'UMINUS', '+': 'UPLUS', '!': 'NOT'}[op])
            case BinOp('&&' | '||' as op, left, right):
                self.compile_expr(left)
                self.emit('BOOL')
                self.emit('DUP')
                if op == '||':
                    self.emit('NOT')
                skip_right = self.emit('JUMP_IF_FALSE')
                self.emit('POP')
                self.compile_expr(right)
                self.emit('BOOL')
                self.patch(skip_right)
            case BinOp(op, left, right):
                self.compile_expr(left)
                self.compile_expr(right)
                self.emit(BINARY[op])
            case _:
                raise TypeError(f'неподдерживаемое выражение: {node!r}')

    def compile_body(self, body):
        for node in body:
            match node:
                case Assign(name, op, value):
                    index = self.var_index(name)
                    if op != '=':
                        self.emit('LOAD_VAR', index)
                    self.compile_expr(value)
                    if op != '=':
                        self.emit(BINARY[op[0]])
                    self.emit('STORE_VAR', index)
                case Declaration(name, _, value):
                    if value is None:
                        self.load_constant(None)
                    else:
                        self.compile_expr(value)
                    self.emit('STORE_VAR', self.var_index(name))
                case Print(values):
                    for value in values:
                        self.compile_expr(value)
                    self.emit('PRINT', None if len(values) == 1 else len(values))
                case If(condition, then, otherwise):
                    self.compile_expr(condition)
                    skip_then = self.emit('JUMP_IF_FALSE')
                    self.compile_body(then)
                    if otherwise:
                        skip_else = self.emit('JUMP_FWD')
                        self.patch(skip_then)
                        self.compile_body(otherwise)
                        self.patch(skip_else)
                    else:
                        self.patch(skip_then)
                case While(condition, body):
                    start = len(self.code)
                    self.compile_expr(condition)
                    exit_loop = self.emit('JUMP_IF_FALSE')
                    self.compile_body(body)
                    self.emit('LOOP', start)
                    self.patch(exit_loop)
                case Block(body):
                    self.compile_body(body)
                case Return(value):
                    if value is None:
                        self.load_constant(None)
                    else:
                        self.compile_expr(value)
                    self.emit('RETURN')
                case _:
                    raise TypeError(f'неподдерживаемый оператор: {node!r}')

    def compile(self, program):
        self.__init__()
        self.compile_body(program.body)
        self.emit('HALT')
        return self
