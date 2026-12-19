def disasm(compiler):
    return '\n'.join(f'{index:3}  {instruction.op:<14}' +
                     ('' if instruction.arg is None else f' {instruction.arg}')
                     for index, instruction in enumerate(compiler.code))
