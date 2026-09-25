"""M007: strings, print/io, standalone hello executable."""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from language.interpreter import execute, interpret
from language.ir import IrError, StrLit
from language.parser import ParseError, parse
from language.standalone import StandaloneError, build_and_run, build_executable, run_executable
from language.strings import StringError, decode_string_literal, utf8_bytes

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / 'language' / 'examples'


class StringLiteralTests(unittest.TestCase):
    def test_empty_string(self):
        self.assertEqual(decode_string_literal(''), '')
        prog = parse('let s = const_str("")\nlet u = print_str(s)\nreturn u\n')
        self.assertEqual(execute(prog).stdout, b'')

    def test_escapes(self):
        self.assertEqual(decode_string_literal('a\\nb\\tc\\\\\\"'), 'a\nb\tc\\"')
        self.assertEqual(decode_string_literal('\\u{1F600}'), '\U0001F600')
        self.assertEqual(utf8_bytes('\u00e9'), 'é'.encode('utf-8'))

    def test_unicode_in_source(self):
        prog = parse('let s = const_str("café")\nlet u = print_str(s)\nreturn u\n')
        self.assertEqual(execute(prog).stdout, 'café'.encode('utf-8'))

    def test_invalid_escape_rejected(self):
        with self.assertRaises(ParseError):
            parse(r'let s = const_str("\q")\nreturn s\n')
        with self.assertRaises(StringError):
            decode_string_literal(r'\u{d800}')
        with self.assertRaises(StringError):
            decode_string_literal(r'\u{110000}')

    def test_unsafe_io_still_rejected(self):
        with self.assertRaises(IrError):
            parse('let u = store_global_u64(1)\nreturn u\n')


class PrintIoTests(unittest.TestCase):
    def test_hello_interpreter(self):
        src = (EXAMPLES / 'hello.ax').read_text()
        result = execute(parse(src))
        self.assertEqual(result.stdout, b'Hello, world!\n')
        self.assertEqual(result.exit_code, 0)
        self.assertIsNone(result.value)

    def test_print_literal_shape(self):
        src = 'fn main() -> unit\nlet u = print_str("hi\\n")\nreturn u\n'
        result = execute(parse(src))
        self.assertEqual(result.stdout, b'hi\n')


@unittest.skipUnless(
    sys.platform == 'darwin' and platform.machine() == 'arm64' and shutil.which('clang'),
    'requires macOS arm64 and clang')
class StandaloneHelloTests(unittest.TestCase):
    def test_hello_build_run(self):
        src = (EXAMPLES / 'hello.ax').read_text()
        interp, native = build_and_run(src)
        self.assertEqual(interp.stdout, b'Hello, world!\n')
        self.assertEqual(native.stdout, b'Hello, world!\n')
        self.assertEqual(native.exit_code, 0)

    def test_runs_without_python_or_repo(self):
        src = (EXAMPLES / 'hello.ax').read_text()
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / 'hello'
            build_executable(src, exe)
            # Empty PATH, cwd outside repo, no python.
            env = {'PATH': '/usr/bin:/bin'}
            proc = subprocess.run(
                [str(exe)],
                cwd='/',
                env=env,
                capture_output=True,
            )
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b'Hello, world!\n')

    def test_invalid_program_no_executable(self):
        out = Path(tempfile.mkdtemp()) / 'should_not_exist'
        try:
            with self.assertRaises(StandaloneError):
                build_executable('let x = const_u64(1)\nreturn x\n', out)
            self.assertFalse(out.is_file())
        finally:
            if out.parent.is_dir():
                shutil.rmtree(out.parent, ignore_errors=True)

    def test_lab_lang_build_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'hello'
            proc = subprocess.run(
                [sys.executable, str(ROOT / 'lab.py'), 'lang-build',
                 '--source', str(EXAMPLES / 'hello.ax'),
                 '--output', str(out)],
                cwd=str(ROOT), capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(out.is_file())
            proc2 = subprocess.run([str(out)], capture_output=True)
            self.assertEqual(proc2.returncode, 0)
            self.assertEqual(proc2.stdout, b'Hello, world!\n')


if __name__ == '__main__':
    unittest.main()
