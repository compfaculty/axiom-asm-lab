"""Standalone AArch64 Mach-O generation for print programs (M007)."""
from __future__ import annotations

import os
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

from .interpreter import ExecResult, execute
from .ir import Program, StrLit, Ty, typecheck
from .parser import ParseError, parse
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
    """Emit macOS arm64 assembly: write(1, msg, len); return 0 from _main."""
    n = len(message)
    if n == 0:
        data = "    /* empty message */\n"
    else:
        byte_list = ', '.join(str(b) for b in message)
        data = f"    .byte {byte_list}\n"
    # Preserve FP/LR around bl _write (AAPCS64 / macOS arm64 ABI).
    asm = f"""\
    .section __TEXT,__text,regular,pure_instructions
    .globl _main
    .p2align 2
_main:
    stp x29, x30, [sp, #-16]!
    mov x29, sp
    mov x0, #1
    adrp x1, msg@PAGE
    add x1, x1, msg@PAGEOFF
    mov x2, #{n}
    bl _write
    mov w0, #0
    ldp x29, x30, [sp], #16
    ret

    .section __TEXT,__const
    .p2align 0
msg:
{data}"""
    dest.write_text(asm)


def build_executable(source: str, output: Path, *, work_dir: Optional[Path] = None) -> Path:
    """Parse, typecheck, emit asm, link with clang. On failure, no executable remains."""
    output = Path(output)
    try:
        prog = parse(source)
        standalone = classify_standalone(prog)
    except (ParseError, StandaloneError, ValueError) as exc:
        if output.is_file():
            output.unlink()
        raise StandaloneError(str(exc)) from exc

    own_tmp = work_dir is None
    tmp = Path(work_dir) if work_dir else Path(tempfile.mkdtemp(prefix='axiom_lang_'))
    try:
        asm_path = tmp / 'prog.s'
        emit_standalone_asm(standalone.message, asm_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        # Refuse to leave a partial binary: write to temp then rename.
        tmp_out = tmp / 'a.out'
        if tmp_out.exists():
            tmp_out.unlink()
        cmd = [
            'clang', '-arch', 'arm64', '-O0',
            str(asm_path), '-o', str(tmp_out),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            if output.is_file():
                output.unlink()
            raise StandaloneError(
                'link failed: ' + (proc.stderr or proc.stdout or str(proc.returncode)))
        # Atomic replace into destination.
        if output.exists():
            output.unlink()
        os.replace(tmp_out, output)
        return output
    except StandaloneError:
        if output.is_file():
            output.unlink()
        raise
    finally:
        if own_tmp:
            # Best-effort cleanup of work dir contents.
            for p in tmp.glob('*'):
                try:
                    p.unlink()
                except OSError:
                    pass
            try:
                tmp.rmdir()
            except OSError:
                pass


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
        build_executable(source, exe, work_dir=Path(tmp))
        native = run_executable(exe, timeout=timeout)
    return interp, native
