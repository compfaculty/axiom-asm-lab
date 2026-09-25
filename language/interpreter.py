"""Reference interpreter for typed IR (oracle for lowering)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from kernels import find_u8 as find_k
from kernels import map_filter_u64 as mf_k
from kernels import sum_u64 as sum_k

from .ir import Expr, IrError, Program, StrLit, Ty, typecheck


MASK = (1 << 64) - 1


@dataclass
class ExecResult:
    """Result of executing a program, including I/O side effects."""
    value: Any
    stdout: bytes = b''
    exit_code: int = 0


def interpret(prog: Program) -> Any:
    """Evaluate and return the program result value (kernel oracle path)."""
    return execute(prog).value


def execute(prog: Program) -> ExecResult:
    """Evaluate with I/O capture. Successful termination yields exit_code 0."""
    prog = typecheck(prog)
    env: Dict[str, Any] = {}
    chunks: List[bytes] = []
    for let in prog.lets:
        env[let.name] = _eval(let.expr, env, chunks)
    return ExecResult(value=env[prog.ret], stdout=b''.join(chunks), exit_code=0)


def _eval(expr: Expr, env: Dict[str, Any], chunks: List[bytes]) -> Any:
    op = expr.op
    args = expr.args
    if op == 'const_u64':
        return int(args[0]) & MASK
    if op == 'const_u8':
        return int(args[0]) & 0xFF
    if op == 'const_str':
        assert isinstance(args[0], StrLit)
        return args[0].value
    if op == 'array_u64':
        return [int(x) & MASK for x in args]
    if op == 'array_u8':
        return [int(x) & 0xFF for x in args]
    if op == 'reduce_sum_u64_wrap':
        arr = env[args[0]]
        return sum_k.oracle(arr)
    if op == 'find_u8':
        arr = env[args[0]]
        needle = env[args[1]] if isinstance(args[1], str) else int(args[1]) & 0xFF
        return find_k.oracle(arr, needle)
    if op == 'map_filter_even_shr1_u64':
        arr = env[args[0]]
        return mf_k.oracle(arr)
    if op == 'print_str':
        if isinstance(args[0], StrLit):
            text = args[0].value
        else:
            text = env[args[0]]
        if not isinstance(text, str):
            raise IrError('print_str value is not str')
        chunks.append(text.encode('utf-8'))
        return None  # unit
    raise IrError(f'cannot evaluate op {op}')


def program_sum(values: List[int]) -> Program:
    from .ir import Let
    return Program(
        name='sum_example',
        lets=[
            Let('a', Expr('array_u64', list(values))),
            Let('s', Expr('reduce_sum_u64_wrap', ['a'])),
        ],
        ret='s',
    )


def program_find(buf: List[int], needle: int) -> Program:
    from .ir import Let
    return Program(
        name='find_example',
        lets=[
            Let('a', Expr('array_u8', list(buf))),
            Let('n', Expr('const_u8', [needle])),
            Let('i', Expr('find_u8', ['a', 'n'])),
        ],
        ret='i',
    )


def program_map_filter(values: List[int]) -> Program:
    from .ir import Let
    return Program(
        name='map_filter_example',
        lets=[
            Let('a', Expr('array_u64', list(values))),
            Let('b', Expr('map_filter_even_shr1_u64', ['a'])),
        ],
        ret='b',
    )
