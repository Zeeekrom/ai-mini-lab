"""Unit tests for clean-room BasicByteBPE and RegexByteBPE."""

from __future__ import annotations

import pytest
import tiktoken

from bpe_lab import BasicByteBPE, RegexByteBPE
from corpus import TRAIN_BILINGUAL, UTF8_EDGE_PROBE


@pytest.mark.parametrize("cls", [BasicByteBPE, RegexByteBPE])
def test_roundtrip_ascii_chinese_and_emoji(cls: type[BasicByteBPE | RegexByteBPE]) -> None:
    tok = cls()
    tok.train(TRAIN_BILINGUAL, vocab_size=320)
    samples = [
        "",
        "Hello, BPE world! 12345",
        "中文测试：字节对编码与模型分词。",
        UTF8_EDGE_PROBE,
    ]
    for sample in samples:
        ids = tok.encode(sample)
        assert tok.decode(ids, errors="strict") == sample


def test_regex_bpe_never_merges_across_whitespace_or_punctuation() -> None:
    tok = RegexByteBPE()
    tok.train("model model. model, model! model? " * 20, vocab_size=280)
    for token_id, raw_bytes in tok.vocab.items():
        if token_id < 256:
            continue
        text = raw_bytes.decode("utf-8", errors="strict")
        # Merged tokens must not contain both alphanumeric letters and punctuation like '.' or ','
        assert not (
            any(c.isalnum() for c in text) and any(c in ".,!?" for c in text)
        ), f"Unexpected cross-boundary merge: {text!r}"


def test_special_tokens_handling() -> None:
    tok = RegexByteBPE()
    tok.train("alpha beta gamma alpha beta", vocab_size=262)
    tok.register_special_tokens({"<|endoftext|>": 1000, "<|sep|>": 1001})

    text = "alpha<|sep|>beta<|endoftext|>"
    ids_all = tok.encode(text, allowed_special="all")
    assert 1001 in ids_all and 1000 in ids_all
    assert tok.decode(ids_all) == text

    ids_none = tok.encode(text, allowed_special="none")
    assert 1001 not in ids_none and 1000 not in ids_none
    assert tok.decode(ids_none) == text


def test_save_and_load_roundtrip(tmp_path) -> None:
    tok = RegexByteBPE()
    tok.train("测试保存和加载 save load save load", vocab_size=270)
    tok.register_special_tokens({"<|bos|>": 999})
    save_path = tmp_path / "tok.json"
    tok.save(save_path)

    loaded = RegexByteBPE.load(save_path)
    sample = "<|bos|>测试保存 save"
    assert loaded.encode(sample, allowed_special="all") == tok.encode(
        sample, allowed_special="all"
    )
    assert loaded.decode(loaded.encode(sample, allowed_special="all")) == sample


def test_truncated_utf8_token_stream_raises_under_strict_decode() -> None:
    tok = RegexByteBPE()
    tok.train("hello world", vocab_size=260)  # Chinese bytes remain unmerged (3 tokens/char)
    ids = tok.encode("中")
    assert len(ids) == 3
    with pytest.raises(UnicodeDecodeError):
        tok.decode(ids[:2], errors="strict")
    assert tok.decode(ids[:2], errors="replace") == "\ufffd"


def test_tiktoken_o200k_beats_cl100k_on_chinese() -> None:
    cl100k = tiktoken.get_encoding("cl100k_base")
    o200k = tiktoken.get_encoding("o200k_base")
    zh = "字节对编码在中文技术笔记中的压缩效率评测。" * 3
    assert len(o200k.encode(zh)) < len(cl100k.encode(zh))
