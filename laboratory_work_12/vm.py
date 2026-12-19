from operator import add, eq, ge, gt, le, lt, mod, mul, ne, neg, pos, sub, truediv


BINARY_OPS = {
    'ADD': add, 'SUB': sub, 'MUL': mul, 'DIV': truediv, 'MOD': mod,
    'EQ': eq, 'NE': ne, 'LT': lt, 'LE': le, 'GT': gt, 'GE': ge,
}
UNARY_OPS = {'UMINUS': neg, 'UPLUS': pos, 'NOT': lambda value: not value, 'BOOL': bool}
UNSET = object()


def run(compiler, write=print):
    stack = []
    values = [UNSET] * len(compiler.names)
    names = tuple(compiler.names)
    code = compiler.code
    ip = 0

    def pop():
        if not stack:
            raise RuntimeError('пустой стек вычислений')
        return stack.pop()

    while 0 <= ip < len(code):
        instruction = code[ip]
        ip += 1
        op, arg = instruction.op, instruction.arg
        if op == 'LOAD_CONST':
            stack.append(compiler.consts[arg])
        elif op == 'LOAD_VAR':
            value = values[arg]
            if value is UNSET:
                raise RuntimeError(f'неизвестная переменная {names[arg]}')
            stack.append(value)
        elif op == 'STORE_VAR':
            values[arg] = pop()
        elif op in BINARY_OPS:
            right, left = pop(), pop()
            stack.append(BINARY_OPS[op](left, right))
        elif op in UNARY_OPS:
            stack.append(UNARY_OPS[op](pop()))
        elif op == 'DUP':
            value = pop()
            stack.extend((value, value))
        elif op == 'POP':
            pop()
        elif op in {'JUMP_FWD', 'LOOP'}:
            ip = arg
        elif op == 'JUMP_IF_FALSE':
            if not pop():
                ip = arg
        elif op == 'PRINT':
            arguments = [pop() for _ in range(1 if arg is None else arg)]
            write(*reversed(arguments))
        elif op in {'RETURN', 'HALT'}:
            result = pop() if op == 'RETURN' else None
            if stack:
                raise RuntimeError('при завершении стек должен быть пуст')
            return result
        else:
            raise RuntimeError(f'неизвестная инструкция {op}')
    raise RuntimeError('выход за пределы байткода')
