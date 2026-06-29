# DEF CON 34 — Puzzled Hackers CTF 05 — "Bite My Shiny Metal Hex"

A walkthrough of how this puzzle was assessed and solved, plus a small,
reusable repeating-key **XOR tool** built along the way.

> No spoilers: this writeup walks the full *process* and stops just short of
> the final flag.

## The artifacts

| File | What it is |
| --- | --- |
| `clue.txt` | The puzzle prompt (Futurama meets *Johnny Mnemonic*, 1995). |
| `puzzle5.jpg` | The poster image that shipped with the clue. |
| `hex.txt` | A short, colon-separated hex string — the encrypted payload. |
| `xor_decrypt.py` | Reusable repeating-key XOR tool (encrypt + decrypt). |

## Step 1 — Assess the files and get a foothold

Before guessing at anything, confirm what each artifact actually *is*:

```bash
file puzzle5.jpg                 # confirm it's a real JPEG, not something renamed
exiftool -a -u -g1 puzzle5.jpg  # look for odd/unexpected metadata
strings puzzle5.jpg             # scan for any plaintext hiding in the file
```

The image checked out as a valid JPEG with nothing obviously suspicious in
metadata or strings — but the clue heavily hints the **poster is carrying
something** (the whole "data stuffed in your head" theme). That points to
steganography:

```bash
steghide extract -sf puzzle5.jpg   # pulls a hidden payload out of the image
```

That extraction yields a hidden text clue — a quote in the spirit of the
source material — whose punchline is the important part:

> **[REDACTED]**

So now we have two things: an encrypted blob (`hex.txt`) and a likely key.

## Step 2 — Why this is (probably) XOR

A bit of reasoning before reaching for tools:

- The payload in `hex.txt` is **short** (only 32 bytes).
- The hinted key [REDACTED] is **very short** (5 characters).
- The clue frames the key as the thing that makes the data "less scrambled."

A short ciphertext paired with a short, repeating key phrase is the classic
signature of a **repeating-key XOR** cipher. It's cheap to try, symmetric, and
extremely common in CTFs — so it's the first thing worth testing.

## Step 3 — The XOR tool

`xor_decrypt.py` is intentionally **pure XOR** — nothing else baked in — so it
stays reusable for future puzzles. Because XOR is its own inverse, the same
math both encrypts and decrypts; the script exposes both as clearly named
functions:

```python
xor_encrypt(data, key)   # plaintext  -> ciphertext
xor_decrypt(data, key)   # ciphertext -> plaintext
# both just call xor_bytes(data, key) under the hood — XOR is symmetric
```

Two modes on the command line:

- `--mode decrypt` (default): reads **hex** in, writes **raw bytes** out.
- `--mode encrypt`: reads **raw bytes** in, writes **hex** out.

A deliberate design choice: the result goes to **stdout**, while all status
messages go to **stderr**. That keeps the data stream clean so the tool drops
naturally into a shell pipeline (the status lines still show on your terminal).

## Step 4 — Decode workflow

Run the XOR step and look at what comes out:

```bash
python3 xor_decrypt.py -i hex.txt -k [REDACTED]
```

The XOR output is **not** the flag — but it isn't random garbage either. It's a
clean block of text that looks an awful lot like **structured data**...
One more decode to go! Since stdout is pipe-friendly, finishing it is a single pipe:

```bash
python3 xor_decrypt.py -i hex.txt -k [REDACTED] | [REDACTED]
```

The flag follows the familiar `PH{ ... }` format — left here for you to reveal yourself. 🙂

## Tooling reference

```text
# Decrypt a hex payload (XOR only), then base64-decode it
python3 xor_decrypt.py -i hex.txt -k [REDACTED] | [REDACTED]

# Encrypt your own data with a repeating key (emits hex)
echo -n "secret message" | python3 xor_decrypt.py -m encrypt -k [REDACTED]

# Round-trip sanity check (encrypt then decrypt returns the original)
echo -n "hello" | python3 xor_decrypt.py -m encrypt -k K -q \
                 | python3 xor_decrypt.py -m decrypt -k K -q
```
