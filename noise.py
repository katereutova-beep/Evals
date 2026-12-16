"""Noise generator: char_noise / word_noise. Standard library only. Same seed -> same output."""
import argparse
import random
import sys

KEYBOARD = {
    "q": "wa", "w": "qes", "e": "wrd", "r": "etf", "t": "ryg", "y": "tuh", "u": "yij",
    "i": "uok", "o": "ipl", "p": "ol", "a": "qsz", "s": "awdx", "d": "sefc", "f": "drgv",
    "g": "fthb", "h": "gyjn", "j": "hukm", "k": "jil", "l": "kop", "z": "asx", "x": "zsdc",
    "c": "xdfv", "v": "cfgb", "b": "vghn", "n": "bhjm", "m": "njk",
}
RANDOM_WORDS = ["banana", "spaceship", "violin", "cactus", "umbrella", "pyramid", "lantern",
                "volcano", "teapot", "dolphin", "marble", "rocket", "pillow", "glacier", "button"]


def char_noise(text, level, seed):
    """Corrupt a fraction `level` of letters: keyboard neighbour, delete, or swap with next."""
    rng = random.Random(seed)
    chars = list(text)
    letters = [i for i, c in enumerate(chars) if c.isalpha()]
    k = round(len(letters) * level)
    chosen = set(rng.sample(letters, k)) if k else set()
    out, i = [], 0
    while i < len(chars):
        c = chars[i]
        if i in chosen:
            op = rng.choice(["replace", "delete", "swap"])
            if op == "delete":
                i += 1
                continue
            if op == "swap" and i + 1 < len(chars) and chars[i + 1].isalpha():
                out.extend([chars[i + 1], c])
                i += 2
                continue
            nb = KEYBOARD.get(c.lower())
            if nb:
                r = rng.choice(nb)
                out.append(r.upper() if c.isupper() else r)
            else:
                out.append(c)
        else:
            out.append(c)
        i += 1
    return "".join(out)


def word_noise(text, level, seed):
    """Replace a fraction `level` of words with random unrelated words. Keeps punctuation."""
    rng = random.Random(seed)
    tokens = text.split(" ")
    idx = [i for i, t in enumerate(tokens) if any(ch.isalpha() for ch in t)]
    k = round(len(idx) * level)
    for i in (rng.sample(idx, k) if k else []):
        t = tokens[i]
        lead = len(t) - len(t.lstrip("\"'([{"))
        trail = len(t) - len(t.rstrip(".,;:!?\"')]}"))
        core_end = len(t) - trail if trail else len(t)
        tokens[i] = t[:lead] + rng.choice(RANDOM_WORDS) + t[core_end:]
    return " ".join(tokens)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--type", choices=["char", "word"], required=True)
    ap.add_argument("--level", type=float, default=0.2)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    text = open(a.file, encoding="utf-8").read().strip()
    fn = char_noise if a.type == "char" else word_noise
    sys.stdout.reconfigure(encoding="utf-8")
    print(fn(text, a.level, a.seed))


if __name__ == "__main__":
    main()
