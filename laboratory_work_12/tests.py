from operator import add, eq, ge, gt, le, lt, mod, mul, ne, neg, pos, sub, truediv
from random import Random
from statistics import mean
from time import perf_counter

from compiler import Compiler, Instruction, parse_source
from ast_nodes import Assign, BinOp, Block, Declaration, If, Number, Print, Return, Text, UnaryOp, Variable, While
from disasm import disasm
from vm import run


BINARY = {'+': add, '-': sub, '*': mul, '/': truediv, '%': mod, '==': eq, '!=': ne,
          '<': lt, '<=': le, '>': gt, '>=': ge}
UNARY = {'+': pos, '-': neg, '!': lambda value: not value}


def interpret(program, write):
    values = {}

    def evaluate(node):
        match node:
            case Number(value) | Text(value):
                return value
            case Variable(name):
                return values[name]
            case UnaryOp(op, operand):
                return UNARY[op](evaluate(operand))
            case BinOp('&&', left, right):
                return bool(evaluate(left)) and bool(evaluate(right))
            case BinOp('||', left, right):
                return bool(evaluate(left)) or bool(evaluate(right))
            case BinOp(op, left, right):
                return BINARY[op](evaluate(left), evaluate(right))
        raise TypeError(node)

    def statements(body):
        for node in body:
            match node:
                case Assign(name, '=', value):
                    values[name] = evaluate(value)
                case Assign(name, op, value):
                    values[name] = BINARY[op[0]](values[name], evaluate(value))
                case Declaration(name, _, value):
                    values[name] = evaluate(value) if value is not None else None
                case Print(items):
                    write(*(evaluate(value) for value in items))
                case If(cond, then, otherwise):
                    result = statements(then if evaluate(cond) else otherwise)
                    if result is not None:
                        return result
                case While(cond, loop):
                    while evaluate(cond):
                        result = statements(loop)
                        if result is not None:
                            return result
                case Block(inner):
                    result = statements(inner)
                    if result is not None:
                        return result
                case Return(value):
                    return (evaluate(value) if value is not None else None,)
        return None

    result = statements(program.body)
    return result[0] if result is not None else None


def program(body):
    return parse_source(f'программа Тест {{ {body} }} конец')


def compare(body, expected=None):
    tree = program(body)
    compiled = Compiler().compile(tree)
    a, b = [], []
    tree_return = interpret(tree, lambda *values: a.append(values))
    vm_return = run(compiled, lambda *values: b.append(values))
    assert (a, tree_return) == (b, vm_return)
    if expected is not None:
        assert b == expected, b
    return compiled


def run_tests():
    compiled = compare('x = 3; печать(x * x + 1);', [(10,)])
    assert [(item.op, item.arg) for item in compiled.code] == [
        ('LOAD_CONST', 0), ('STORE_VAR', 0), ('LOAD_VAR', 0), ('LOAD_VAR', 0),
        ('MUL', None), ('LOAD_CONST', 1), ('ADD', None), ('PRINT', None), ('HALT', None),
    ]
    assert [line.split()[1] for line in disasm(compiled).splitlines()] == [item.op for item in compiled.code]
    compare('a = 9; b = a - 5; c = b / 2; печать(b, c);', [(4, 2.0)])
    compare('печать(0 and (1 / 0), 1 or missing, not 0, not 1, 1 and 2, 0 or 0);',
            [(False, True, True, False, True, False)])
    compare('печать(1 && 2 || 0, !0, 7 % 4, 2 != 3, 5 >= 5, 1 <= 2);', [(True, True, 3, True, True, True)])
    nested = compare('i = 0; пока i < 2 { j = 0; пока j < 3 { если j == 1 { печать(i); } иначе { печать(j); } j += 1; } i += 1; }',
                     [(0,), (0,), (2,), (0,), (1,), (2,)])
    for index, instruction in enumerate(nested.code):
        if instruction.op in {'JUMP_FWD', 'JUMP_IF_FALSE'}:
            assert index < instruction.arg < len(nested.code)
        elif instruction.op == 'LOOP':
            assert 0 <= instruction.arg < index
    compare('x : целое = 3; { если x { возврат x; } } печать(99);', [])
    for source, expected_type in [('печать(3 / 0);', ZeroDivisionError), ('печать(неизвестно);', RuntimeError)]:
        try:
            run(Compiler().compile(program(source)))
        except expected_type:
            pass
        else:
            raise AssertionError(source)

    bad = Compiler()
    bad.load_constant(1)
    bad.emit('HALT')
    try:
        run(bad)
    except RuntimeError as error:
        assert 'стек должен быть пуст' in str(error)
    else:
        raise AssertionError('HALT с непустым стеком')
    bad.code = [Instruction('POP'), Instruction('HALT')]
    try:
        run(bad)
    except RuntimeError as error:
        assert 'пустой стек' in str(error)
    else:
        raise AssertionError('POP с пустым стеком')

    random = Random(1201)
    for _ in range(50):
        start, step, limit, divisor = (random.randint(1, bound) for bound in (20, 7, 12, 8))
        compare(f'x = {start}; i = 0; пока i < {limit} {{ если i % 2 == 0 '
                f'{{ x += {step}; }} иначе {{ x -= {divisor}; }} i += 1; }} '
                f'печать(x, x / {divisor}, x > 0 and i == {limit});')


def benchmark():
    limit = 10000
    body = (f'i = 0; s = 0; пока i < {limit} {{ '
            'если i % 2 == 0 { s += i; } иначе { s -= i; } i += 1; } печать(s);')
    tree = program(body)
    code = Compiler().compile(tree)

    def python_version(write):
        i, s = 0, 0
        while i < limit:
            if i % 2 == 0:
                s += i
            else:
                s -= i
            i += 1
        write(s)

    versions = [('CPython', python_version), ('Интерпретация АСТ', lambda write: interpret(tree, write)),
                ('Стековая ВМ', lambda write: run(code, write))]
    measurements = []
    for name, execute in versions:
        times = []
        for _ in range(5):
            output = []
            start = perf_counter()
            execute(output.append)
            times.append((perf_counter() - start) * 1000)
            assert output == [-5000]
        measurements.append((name, times, mean(times)))
    return limit, len(code.code), measurements


if __name__ == '__main__':
    run_tests()
    print('Проверки пройдены, результаты 50 программ совпали.')
    limit, size, results = benchmark()
    print(f'{limit} итераций, {size} инструкций; среднее пяти замеров:')
    for name, _, avg in results:
        print(f'{name}: {avg:.3f} мс')
