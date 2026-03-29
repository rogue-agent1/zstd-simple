#!/usr/bin/env python3
"""Simple dictionary-based compression inspired by Zstandard."""
import sys

class DictCompressor:
    def __init__(self, dict_size=4096, min_match=3):
        self.dict_size, self.min_match = dict_size, min_match
    def compress(self, data):
        if isinstance(data, str): data = data.encode()
        n = len(data); tokens = []; i = 0
        while i < n:
            best_off = best_len = 0
            start = max(0, i - self.dict_size)
            for j in range(start, i):
                l = 0
                while i+l < n and data[j+l] == data[i+l] and l < 258: l += 1
                if l >= self.min_match and l > best_len:
                    best_off, best_len = i-j, l
            if best_len >= self.min_match:
                tokens.append((best_off, best_len)); i += best_len
            else:
                tokens.append((0, data[i])); i += 1
        return tokens
    def decompress(self, tokens):
        out = bytearray()
        for tok in tokens:
            if tok[0] == 0: out.append(tok[1])
            else:
                off, length = tok
                start = len(out) - off
                for i in range(length): out.append(out[start+i])
        return bytes(out)

def main():
    text = "the quick brown fox jumps over the lazy dog. " * 5
    c = DictCompressor()
    tokens = c.compress(text)
    restored = c.decompress(tokens).decode()
    print(f"Original: {len(text)}, Tokens: {len(tokens)}")
    print(f"Roundtrip: {restored == text}")

if __name__ == "__main__": main()
