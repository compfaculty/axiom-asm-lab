"""Standalone AArch64 Mach-O generation for print programs (M007)."""
from __future__ import annotations

import os
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

from .interpreter import ExecResult, execute
from .ir import Program, StrLit, Ty, typecheck
from .parser import parse
from .strings import utf8_bytes


class StandaloneError(ValueError):
    """Cannot lower or link a standalone program."""


@dataclass(frozen=True)
class StandaloneProgram:
    """A program that prints UTF-8 bytes and exits 0."""
    message: bytes
    name: str = 'main'


def classify_standalone(prog: Program) -> StandaloneProgram:
    """Accept only print-only shapes used by hello.ax."""
    prog = typecheck(prog)
    # Shape A: const_str + print_str(var) + return unit
    ops = [let.expr.op for let in prog.lets]
    if ops == ['const_str', 'print_str']:
        c, p = prog.lets
        if (isinstance(c.expr.args[0], StrLit)
                and p.expr.args == [c.name]
                and prog.ret == p.name
                and p.expr.ty == Ty.UNIT):
            return StandaloneProgram(utf8_bytes(c.expr.args[0].value), prog.name)
    # Shape B: print_str("...") directly
    if ops == ['print_str']:
        p = prog.lets[0]
        if (isinstance(p.expr.args[0], StrLit)
                and prog.ret == p.name
                and p.expr.ty == Ty.UNIT):
            return StandaloneProgram(utf8_bytes(p.expr.args[0].value), prog.name)
    raise StandaloneError(
        'unsupported program for standalone executable; '
        'expected const_str/print_str or print_str(literal) returning unit')


def emit_standalone_asm(message: bytes, dest: Path) -> None:
    """Emit a macOS arm64 executable that writes the complete UTF-8 message."""
    n = len(message)
    if n == 0:
        data = "    /* empty message */\n"
    else:
        byte_list = ', '.join(str(b) for b in message)
        data = f"    .byte {byte_list}\n"
    # Callee-saved x19/x20 preserve the remaining buffer and length across _write.
    asm = f"""\
    .section __TEXT,__text,regular,pure_instructions
    .globl _main
    .p2align 2
_main:
    stp x29, x30, [sp, #-32]!
    mov x29, sp
    stp x19, x20, [sp, #16]
    adrp x19, message@PAGE
    add x19, x19, message@PAGEOFF
    ldr x20, [x19], #8
    cbz x20, Lsuccess
Lwrite:
    mov x0, #1
    mov x1, x19
    mov x2, x20
    bl _write
    cmp x0, #0
    b.le Lerror
    add x19, x19, x0
    subs x20, x20, x0
    b.ne Lwrite
Lsuccess:
    mov w0, #0
    b Lreturn
Lerror:
    mov w0, #1
Lreturn:
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #32
    ret

    .section __TEXT,__const
    .p2align 3
message:
    .quad {n}
{data}"""
    dest.write_text(asm)


def build_executable(source: str, output: Path) -> Path:
    """Build a standalone program without replacing an existing destination."""
    output = Path(output)
    try:
        standalone = classify_standalone(parse(source))
    except ValueError as exc:
        raise StandaloneError(str(exc)) from exc

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.axiom-lang-', dir=output.parent) as scratch:
        tmp = Path(scratch)
        asm_path = tmp / 'prog.s'
        emit_standalone_asm(standalone.message, asm_path)
        tmp_out = tmp / 'a.out'
        cmd = [
            'clang', '-arch', 'arm64', '-O0',
            str(asm_path), '-o', str(tmp_out),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise StandaloneError(
                'link failed: ' + (proc.stderr or proc.stdout or str(proc.returncode)))
        # Publish atomically on the destination filesystem, including when builds race.
        try:
            os.link(tmp_out, output)
        except FileExistsError as exc:
            raise StandaloneError(f'refusing to overwrite {output}') from exc
    return output


def run_executable(exe: Path, *, timeout: float = 10.0) -> ExecResult:
    proc = subprocess.run(
        [str(exe)], capture_output=True, timeout=timeout)
    return ExecResult(
        value=None,
        stdout=proc.stdout,
        exit_code=int(proc.returncode),
    )


def build_and_run(source: str, *, timeout: float = 10.0) -> Tuple[ExecResult, ExecResult]:
    """Return (interpreter_result, native_result) for a print program."""
    interp = execute(parse(source))
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / 'prog'
        build_executable(source, exe)
        native = run_executable(exe, timeout=timeout)
    return interp, native
