#!/usr/bin/env python3
"""Pure repeating-key XOR tool (encrypt + decrypt).

XOR is *symmetric*: encrypting and decrypting are the exact same byte
operation. The two named wrappers below exist purely for readability, so
calling code states its intent clearly.

Typical CTF workflow -- decrypt a hex payload, then base64-decode the result
using the shell pipe:

    python3 xor_decrypt.py -i hex.txt -k LoTek | base64 -d

Design notes:
  * The XOR result is written to STDOUT (binary-safe) so it can be piped
    straight into other tools like `base64 -d`.
  * All human-readable status text goes to STDERR, so it never contaminates
    the piped data on STDOUT.
"""

import argparse
import re
import sys


def xor_bytes(data: bytes, key: bytes) -> bytes:
    """Core repeating-key XOR. This single function is the whole algorithm."""
    if not key:
        raise ValueError("Key must not be empty.")
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def xor_encrypt(data: bytes, key: bytes) -> bytes:
    """Encrypt plaintext bytes with a repeating key.

    Identical to xor_decrypt because XOR is its own inverse; named separately
    only so the intent is obvious at the call site.
    """
    return xor_bytes(data, key)


def xor_decrypt(data: bytes, key: bytes) -> bytes:
    """Decrypt ciphertext bytes with a repeating key (see xor_encrypt)."""
    return xor_bytes(data, key)


def parse_hex(text: str) -> bytes:
    """Turn a hex string into bytes, ignoring ':', whitespace, and newlines."""
    cleaned = re.sub(r"[^0-9a-fA-F]", "", text)
    if len(cleaned) % 2:
        raise ValueError("Hex input has an odd number of digits.")
    return bytes.fromhex(cleaned)


def read_input(path, as_hex: bool) -> bytes:
    """Read from a file (or stdin when path is None/'-')."""
    raw = sys.stdin.buffer.read() if path in (None, "-") else open(path, "rb").read()
    return parse_hex(raw.decode("utf-8", errors="ignore")) if as_hex else raw


def main() -> int:
    p = argparse.ArgumentParser(description="Repeating-key XOR encrypt/decrypt.")
    p.add_argument("-i", "--input", help="Input file (default: stdin; '-' also means stdin).")
    p.add_argument("-k", "--key", help="Key phrase. If omitted, you are prompted.")
    p.add_argument("-m", "--mode", choices=("decrypt", "encrypt"), default="decrypt",
                   help="decrypt: hex in -> raw bytes out. encrypt: raw in -> hex out. (default: decrypt)")
    p.add_argument("-o", "--output", help="Also write the result to this file.")
    p.add_argument("-q", "--quiet", action="store_true", help="Suppress status messages on stderr.")
    args = p.parse_args()

    def log(msg):
        if not args.quiet:
            print(msg, file=sys.stderr)

    key_str = args.key if args.key is not None else input("Enter key phrase: ").strip()
    key = key_str.encode("utf-8")

    try:
        if args.mode == "decrypt":
            data = read_input(args.input, as_hex=True)
            result = xor_decrypt(data, key)          # raw bytes (often base64 text)
            out_bytes = result
            log(f"[*] mode=decrypt  bytes_in={len(data)}  key={key_str!r}")
            log(f"[*] XOR result (utf-8 view): {result.decode('utf-8', errors='replace')}")
        else:
            data = read_input(args.input, as_hex=False)
            result = xor_encrypt(data, key)
            out_bytes = result.hex().encode("ascii")  # emit hex text
            log(f"[*] mode=encrypt  bytes_in={len(data)}  key={key_str!r}")
            log(f"[*] Hex output: {result.hex()}")
    except (OSError, ValueError) as exc:
        print(f"[!] {exc}", file=sys.stderr)
        return 1

    sys.stdout.buffer.write(out_bytes)
    if sys.stdout.isatty():            # tidy terminal display, clean pipes
        sys.stdout.buffer.write(b"\n")
    sys.stdout.flush()

    if args.output:
        with open(args.output, "wb") as fh:
            fh.write(out_bytes)
        log(f"[+] Wrote result to {args.output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
