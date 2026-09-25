"""String literal decoding for Axiom surface syntax (M007 / T016).

UTF-8 semantics: source files are UTF-8; string contents are Unicode scalar
values encoded as UTF-8 in the program image.

Supported escapes inside double-quoted literals:
  \\n  U+000A
  \\t  U+0009
  \\\\  U+005C
  \\"  U+0022
  \\u{HEX}  Unicode scalar (1–6 hex digits); rejected if not a scalar
            (surrogates and > U+10FFFF are errors)

Unknown escapes and unclosed strings are ParseError.
"""
from __future__ import annotations

from typing import Tuple


class StringError(ValueError):
    """Invalid string literal or escape."""


def decode_string_literal(raw: str) -> str:
    """Decode the interior of a \"...\" literal (quotes already stripped)."""
    out: list[str] = []
    i = 0
    while i < len(raw):
        c = raw[i]
        if c == '\\':
            if i + 1 >= len(raw):
                raise StringError('truncated escape at end of string')
            esc = raw[i + 1]
            if esc == 'n':
                out.append('\n')
                i += 2
            elif esc == 't':
                out.append('\t')
                i += 2
            elif esc == '\\':
                out.append('\\')
                i += 2
            elif esc == '"':
                out.append('"')
                i += 2
            elif esc == 'u':
                if i + 2 >= len(raw) or raw[i + 2] != '{':
                    raise StringError('expected \\u{HEX}')
                j = i + 3
                hexdigits = []
                while j < len(raw) and raw[j] != '}':
                    h = raw[j]
                    if h not in '0123456789abcdefABCDEF':
                        raise StringError(f'invalid hex in \\u{{...}}: {h!r}')
                    hexdigits.append(h)
                    j += 1
                    if len(hexdigits) > 6:
                        raise StringError('\\u{HEX} exceeds 6 hex digits')
                if j >= len(raw) or raw[j] != '}':
                    raise StringError('unclosed \\u{HEX}')
                if not hexdigits:
                    raise StringError('empty \\u{}')
                cp = int(''.join(hexdigits), 16)
                if cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
                    raise StringError(f'invalid Unicode scalar U+{cp:X}')
                out.append(chr(cp))
                i = j + 1
            else:
                raise StringError(f'unknown escape \\{esc}')
            continue
        if c == '"':
            raise StringError('unescaped quote in string interior')
        out.append(c)
        i += 1
    return ''.join(out)


def utf8_bytes(s: str) -> bytes:
    return s.encode('utf-8')


def scan_string(line: str, start: int) -> Tuple[str, int]:
    """Scan a double-quoted string starting at line[start]=='\"'.

    Returns (decoded_value, index_after_closing_quote).
    """
    if start >= len(line) or line[start] != '"':
        raise StringError('expected opening quote')
    i = start + 1
    raw_chars: list[str] = []
    while i < len(line):
        c = line[i]
        if c == '"':
            decoded = decode_string_literal(''.join(raw_chars))
            return decoded, i + 1
        if c == '\\':
            if i + 1 >= len(line):
                raise StringError('truncated escape in string')
            raw_chars.append(c)
            raw_chars.append(line[i + 1])
            # For \\u{...} include through closing brace in raw for decoder.
            if line[i + 1] == 'u':
                j = i + 2
                if j >= len(line) or line[j] != '{':
                    i += 2
                    continue
                raw_chars.append('{')
                j += 1
                while j < len(line) and line[j] != '}':
                    raw_chars.append(line[j])
                    j += 1
                if j >= len(line):
                    raise StringError('unclosed \\u{HEX}')
                raw_chars.append('}')
                i = j + 1
                continue
            i += 2
            continue
        raw_chars.append(c)
        i += 1
    raise StringError('unclosed string literal')
