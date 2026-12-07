"""Clean-room Byte-level BPE implementation inspired by karpathy/minbpe (MIT).

Implements two byte-level BPE variants from scratch:
- BasicByteBPE: merges byte pairs across the entire UTF-8 stream.
- RegexByteBPE: splits text with the GPT-4 regex pattern before training/encoding
  so merges never cross word, number, punctuation, or whitespace boundaries.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Iterable

import regex

# GPT-4 / cl100k_base pre-tokenization pattern (requires the `regex` package for \p{L}/\p{N}).
GPT4_SPLIT_PATTERN = (
    r"""'(?i:[sdmt]|ll|ve|re)|[^\r\n\p{L}\p{N}]?+\p{L}++|\p{N}{1,3}+"""
    r"""| ?[^\s\p{L}\p{N}]++[\r\n]*|\s++$|\s*[\r\n]|\s+(?!\S)|\s"""
)


def count_adjacent_pairs(
    token_ids: list[int], counts: Counter[tuple[int, int]] | None = None
) -> Counter[tuple[int, int]]:
    """Count adjacent token pairs in a sequence, optionally accumulating into `counts`."""
    if counts is None:
        counts = Counter()
    for pair in zip(token_ids, token_ids[1:]):
        counts[pair] += 1
    return counts


def merge_pair(
    token_ids: list[int], pair: tuple[int, int], new_id: int
) -> list[int]:
    """Replace every non-overlapping occurrence of `pair` with `new_id`."""
    merged: list[int] = []
    i = 0
    n = len(token_ids)
    a, b = pair
    while i < n:
        if i + 1 < n and token_ids[i] == a and token_ids[i + 1] == b:
            merged.append(new_id)
            i += 2
        else:
            merged.append(token_ids[i])
            i += 1
    return merged


def _build_vocab(
    merges: dict[tuple[int, int], int], special_tokens: dict[str, int]
) -> dict[int, bytes]:
    """Reconstruct token-ID -> bytes lookup table from base bytes, merges, and specials."""
    vocab: dict[int, bytes] = {idx: bytes([idx]) for idx in range(256)}
    for (left, right), idx in sorted(merges.items(), key=lambda item: item[1]):
        vocab[idx] = vocab[left] + vocab[right]
    for token_str, idx in special_tokens.items():
        vocab[idx] = token_str.encode("utf-8")
    return vocab


class BaseByteTokenizer:
    """Shared base class for byte-level BPE tokenizers."""

    def __init__(self) -> None:
        self.merges: dict[tuple[int, int], int] = {}
        self.special_tokens: dict[str, int] = {}
        self.inverse_special_tokens: dict[int, str] = {}
        self.vocab: dict[int, bytes] = _build_vocab(self.merges, self.special_tokens)

    @property
    def vocab_size(self) -> int:
        return 256 + len(self.merges) + len(self.special_tokens)

    def _train_on_chunks(self, chunks: Iterable[list[int]], vocab_size: int) -> None:
        """Iteratively merge the most frequent byte pair across pre-split chunks."""
        if vocab_size < 256:
            raise ValueError(f"vocab_size must be >= 256, got {vocab_size}")
        num_merges = vocab_size - 256
        work_chunks = [list(chunk) for chunk in chunks if chunk]
        merges: dict[tuple[int, int], int] = {}

        for step in range(num_merges):
            stats: Counter[tuple[int, int]] = Counter()
            for chunk in work_chunks:
                count_adjacent_pairs(chunk, stats)
            if not stats:
                break
            # Tie-break deterministically by lexicographically smallest pair after max count.
            best_pair = max(stats, key=lambda p: (stats[p], -p[0], -p[1]))
            new_id = 256 + step
            merges[best_pair] = new_id
            work_chunks = [merge_pair(chunk, best_pair, new_id) for chunk in work_chunks]

        self.merges = merges
        self.vocab = _build_vocab(self.merges, self.special_tokens)

    def _encode_bytes(self, raw_bytes: bytes) -> list[int]:
        """Encode a single contiguous byte chunk using learned merge priority."""
        ids = list(raw_bytes)
        while len(ids) >= 2:
            stats = count_adjacent_pairs(ids)
            pair = min(stats, key=lambda p: self.merges.get(p, float("inf")))
            if pair not in self.merges:
                break
            ids = merge_pair(ids, pair, self.merges[pair])
        return ids

    def decode(self, ids: list[int], errors: str = "replace") -> str:
        """Decode token IDs back to text; defaults to U+FFFD on invalid UTF-8 slices."""
        byte_parts: list[bytes] = []
        for idx in ids:
            if idx in self.vocab:
                byte_parts.append(self.vocab[idx])
            elif idx in self.inverse_special_tokens:
                byte_parts.append(self.inverse_special_tokens[idx].encode("utf-8"))
            else:
                raise ValueError(f"Unknown token id: {idx}")
        return b"".join(byte_parts).decode("utf-8", errors=errors)

    def save(self, path: str | Path) -> None:
        """Persist merges and special tokens to a human-readable JSON file."""
        payload = {
            "type": self.__class__.__name__,
            "merges": [[a, b, idx] for (a, b), idx in self.merges.items()],
            "special_tokens": self.special_tokens,
        }
        Path(path).write_text(json.dumps(payload, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "BaseByteTokenizer":
        """Restore a saved tokenizer from JSON."""
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        tok = cls()
        tok.merges = {(a, b): idx for a, b, idx in payload["merges"]}
        tok.special_tokens = {k: int(v) for k, v in payload["special_tokens"].items()}
        tok.inverse_special_tokens = {v: k for k, v in tok.special_tokens.items()}
        tok.vocab = _build_vocab(tok.merges, tok.special_tokens)
        return tok


class BasicByteBPE(BaseByteTokenizer):
    """Minimal byte-level BPE without regex pre-tokenization."""

    def train(self, text: str, vocab_size: int) -> None:
        raw_ids = list(text.encode("utf-8"))
        self._train_on_chunks([raw_ids], vocab_size)

    def encode(self, text: str) -> list[int]:
        return self._encode_bytes(text.encode("utf-8"))


class RegexByteBPE(BaseByteTokenizer):
    """Byte-level BPE with GPT-4 regex pre-tokenization and special token support."""

    def __init__(self, pattern: str = GPT4_SPLIT_PATTERN) -> None:
        super().__init__()
        self.pattern = pattern
        self._compiled = regex.compile(pattern)

    def register_special_tokens(self, special_tokens: dict[str, int]) -> None:
        self.special_tokens = dict(special_tokens)
        self.inverse_special_tokens = {v: k for k, v in self.special_tokens.items()}
        self.vocab = _build_vocab(self.merges, self.special_tokens)

    def train(self, text: str, vocab_size: int) -> None:
        chunks = [
            list(fragment.encode("utf-8"))
            for fragment in regex.findall(self._compiled, text)
        ]
        self._train_on_chunks(chunks, vocab_size)

    def encode_ordinary(self, text: str) -> list[int]:
        """Encode text ignoring special tokens (always splits via regex pattern)."""
        ids: list[int] = []
        for fragment in regex.findall(self._compiled, text):
            ids.extend(self._encode_bytes(fragment.encode("utf-8")))
        return ids

    def encode(
        self, text: str, allowed_special: set[str] | str = "none"
    ) -> list[int]:
        """Encode text with configurable special-token handling ('all', 'none', or set)."""
        if allowed_special == "all":
            special = self.special_tokens
        elif allowed_special == "none":
            special = {}
        elif isinstance(allowed_special, set):
            special = {
                k: v for k, v in self.special_tokens.items() if k in allowed_special
            }
        else:
            raise ValueError(f"Unsupported allowed_special value: {allowed_special!r}")

        if not special:
            return self.encode_ordinary(text)

        special_pat = "(" + "|".join(regex.escape(k) for k in special) + ")"
        ids: list[int] = []
        for part in regex.split(special_pat, text):
            if part in special:
                ids.append(special[part])
            elif part:
                ids.extend(self.encode_ordinary(part))
        return ids
