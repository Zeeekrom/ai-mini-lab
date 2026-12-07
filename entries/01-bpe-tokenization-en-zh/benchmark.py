"""Reproducible benchmark & failure-mode suite for clean-room BPE vs tiktoken."""

from __future__ import annotations

import json
import platform
import re
import sys
import time
from pathlib import Path
from typing import Callable

import tiktoken

from bpe_lab import GPT4_SPLIT_PATTERN, BasicByteBPE, RegexByteBPE
from corpus import (
    EVAL_BILINGUAL,
    EVAL_CODE_JSON,
    EVAL_EN,
    EVAL_ZH,
    PUNCTUATION_PROBE,
    TRAIN_BILINGUAL,
    TRAIN_EN,
    TRAIN_ZH,
    UTF8_EDGE_PROBE,
)

VOCAB_SIZE = 768  # 256 base bytes + 512 learned merges
REPEAT_ENCODE_TIMING = 10


def probe_stdlib_re_failure() -> dict[str, str]:
    """Verify that Python stdlib `re` fails on GPT-4's Unicode property pattern."""
    try:
        re.compile(GPT4_SPLIT_PATTERN)
        return {"status": "unexpected_success", "error": ""}
    except re.error as exc:
        return {"status": "failed_as_expected", "error": f"{type(exc).__name__}: {exc}"}


def measure_encode(
    encode_fn: Callable[[str], list[int]], text: str, repeats: int = REPEAT_ENCODE_TIMING
) -> dict[str, float | int]:
    """Measure token count, compression ratio, and average encoding throughput."""
    ids = encode_fn(text)
    t0 = time.perf_counter()
    for _ in range(repeats):
        encode_fn(text)
    elapsed_s = (time.perf_counter() - t0) / repeats
    raw_bytes = len(text.encode("utf-8"))
    chars = len(text)
    return {
        "bytes": raw_bytes,
        "chars": chars,
        "tokens": len(ids),
        "bytes_per_token": round(raw_bytes / len(ids), 3),
        "tokens_per_char": round(len(ids) / chars, 3),
        "encode_ms": round(elapsed_s * 1000, 3),
        "throughput_kb_s": round((raw_bytes / 1024) / max(elapsed_s, 1e-9), 1),
    }


def analyze_cross_boundary_merges(tok: BasicByteBPE) -> dict[str, object]:
    """Inspect learned merges in BasicByteBPE that glue letters/CJK to whitespace or punctuation."""
    polluted_examples: list[str] = []
    polluted_count = 0
    for idx in sorted(tok.vocab):
        if idx < 256:
            continue
        decoded = tok.vocab[idx].decode("utf-8", errors="replace")
        has_ws = any(ch.isspace() for ch in decoded)
        has_alnum = any(ch.isalnum() for ch in decoded)
        has_punct = any((not ch.isalnum() and not ch.isspace()) for ch in decoded)
        if (has_ws and has_alnum) or (has_punct and has_alnum):
            polluted_count += 1
            if len(polluted_examples) < 12:
                polluted_examples.append(repr(decoded))
    return {
        "total_merges": len(tok.merges),
        "cross_boundary_merges": polluted_count,
        "cross_boundary_ratio": round(polluted_count / max(len(tok.merges), 1), 3),
        "examples": polluted_examples,
    }


def analyze_utf8_truncation(
    name: str,
    encode_fn: Callable[[str], list[int]],
    decode_replace_fn: Callable[[list[int]], str],
    text: str,
) -> dict[str, object]:
    """Count prefix truncation cut points that yield U+FFFD replacement characters."""
    ids = encode_fn(text)
    corrupted_cuts = 0
    sample_corruptions: list[dict[str, object]] = []
    for k in range(1, len(ids)):
        decoded = decode_replace_fn(ids[:k])
        if "\ufffd" in decoded:
            corrupted_cuts += 1
            if len(sample_corruptions) < 4:
                sample_corruptions.append({"cut_k": k, "tail": repr(decoded[-10:])})
    return {
        "tokenizer": name,
        "total_tokens": len(ids),
        "possible_cut_points": max(len(ids) - 1, 0),
        "corrupted_cut_points": corrupted_cuts,
        "corruption_rate": round(corrupted_cuts / max(len(ids) - 1, 1), 3),
        "samples": sample_corruptions,
    }


def run_all() -> dict[str, object]:
    stdlib_re_probe = probe_stdlib_re_failure()

    models: dict[str, object] = {}
    train_timings_ms: dict[str, float] = {}

    specs = [
        ("basic_bilingual_768", BasicByteBPE(), TRAIN_BILINGUAL),
        ("regex_en_only_768", RegexByteBPE(), TRAIN_EN),
        ("regex_zh_only_768", RegexByteBPE(), TRAIN_ZH),
        ("regex_bilingual_768", RegexByteBPE(), TRAIN_BILINGUAL),
    ]
    for name, tok, corpus_text in specs:
        t0 = time.perf_counter()
        tok.train(corpus_text, vocab_size=VOCAB_SIZE)
        train_timings_ms[name] = round((time.perf_counter() - t0) * 1000, 1)
        models[name] = tok

    tiktoken_cl100k = tiktoken.get_encoding("cl100k_base")
    tiktoken_o200k = tiktoken.get_encoding("o200k_base")

    encoders: dict[str, Callable[[str], list[int]]] = {
        name: tok.encode for name, tok in models.items()  # type: ignore[attr-defined]
    }
    encoders["tiktoken_cl100k"] = tiktoken_cl100k.encode
    encoders["tiktoken_o200k"] = tiktoken_o200k.encode

    eval_splits = {
        "eval_en": EVAL_EN,
        "eval_zh": EVAL_ZH,
        "eval_bilingual": EVAL_BILINGUAL,
        "eval_code_json": EVAL_CODE_JSON,
    }

    eval_results: dict[str, dict[str, dict[str, float | int]]] = {}
    for split_name, split_text in eval_splits.items():
        eval_results[split_name] = {
            enc_name: measure_encode(enc_fn, split_text)
            for enc_name, enc_fn in encoders.items()
        }

    # Punctuation probe: compare BasicByteBPE vs RegexByteBPE vs tiktoken
    punctuation_probe = {
        enc_name: {
            "tokens": len(enc_fn(PUNCTUATION_PROBE)),
            "unique_token_ids": len(set(enc_fn(PUNCTUATION_PROBE))),
        }
        for enc_name, enc_fn in encoders.items()
    }

    # Cross-boundary merge pollution on BasicByteBPE
    basic_pollution = analyze_cross_boundary_merges(models["basic_bilingual_768"])  # type: ignore[arg-type]

    # UTF-8 mid-character truncation failure probe
    utf8_truncation = [
        analyze_utf8_truncation(
            "regex_en_only_768",
            models["regex_en_only_768"].encode,  # type: ignore[attr-defined]
            lambda ids: models["regex_en_only_768"].decode(ids, errors="replace"),  # type: ignore[attr-defined]
            UTF8_EDGE_PROBE,
        ),
        analyze_utf8_truncation(
            "regex_bilingual_768",
            models["regex_bilingual_768"].encode,  # type: ignore[attr-defined]
            lambda ids: models["regex_bilingual_768"].decode(ids, errors="replace"),  # type: ignore[attr-defined]
            UTF8_EDGE_PROBE,
        ),
        analyze_utf8_truncation(
            "tiktoken_cl100k",
            tiktoken_cl100k.encode,
            lambda ids: tiktoken_cl100k.decode_bytes(ids).decode("utf-8", errors="replace"),
            UTF8_EDGE_PROBE,
        ),
        analyze_utf8_truncation(
            "tiktoken_o200k",
            tiktoken_o200k.encode,
            lambda ids: tiktoken_o200k.decode_bytes(ids).decode("utf-8", errors="replace"),
            UTF8_EDGE_PROBE,
        ),
    ]

    # Bilingual semantic-cost multiplier (EVAL_ZH tokens / EVAL_EN tokens)
    zh_vs_en_ratio = {
        enc_name: round(
            eval_results["eval_zh"][enc_name]["tokens"]
            / eval_results["eval_en"][enc_name]["tokens"],
            3,
        )
        for enc_name in encoders
    }

    return {
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "tiktoken": tiktoken.__version__,
            "vocab_size_custom": VOCAB_SIZE,
            "train_bytes": {
                "train_en": len(TRAIN_EN.encode("utf-8")),
                "train_zh": len(TRAIN_ZH.encode("utf-8")),
                "train_bilingual": len(TRAIN_BILINGUAL.encode("utf-8")),
            },
        },
        "stdlib_re_probe": stdlib_re_probe,
        "train_timings_ms": train_timings_ms,
        "eval_results": eval_results,
        "zh_vs_en_token_ratio": zh_vs_en_ratio,
        "basic_cross_boundary_pollution": basic_pollution,
        "punctuation_probe": punctuation_probe,
        "utf8_truncation_probe": utf8_truncation,
    }


def main() -> None:
    results = run_all()
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "benchmark_results.json"
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote benchmark results to {out_path}")
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
