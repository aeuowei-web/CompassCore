# CompassCore

**Zero-float, zero-GPU, pure-Python multi-hop evidence retrieval using integer bit-length algebra.**

[中文版 README](README.zh-CN.md) · [Historical 60-Q Downstream QA Log](logs/bench_corecompass_musique_60.md) · [Formal Proofs (`AprioriCore`, Lean 4 `T1–T40`)](https://github.com/aeuowei-web/AprioriCore/blob/main/proofs/README.md)

**Authors:** Taoli & Gemini · **License:** [Apache-2.0](LICENSE) · **Python import:** `corecompass`

---

## 10-Second Quickstart (Zero Dependencies)

Requires only Python 3.10+ (standard library only, no network, no GPU, no model downloads):

```bash
python examples/quickstart.py
python -m unittest discover -s tests -v
```

Expected output:

```text
Query: What fortress is in the childhood town of the Helios Observatory architect?
Autonomous Bridge Chain: ['s1', 's2', 's3']
```

Minimal Python API:

```python
from corecompass import CoreCompass

cc = CoreCompass()
cc.add_shell("s1", "The Helios Observatory was designed by architect Henrik Lindqvist.", title="Helios Observatory")
cc.add_shell("s2", "Henrik Lindqvist spent his childhood in Marstrand.", title="Henrik Lindqvist")
cc.add_shell("s3", "Marstrand is famous for the historic Carlsten Fortress.", title="Marstrand")
cc.add_shell("s4", "Unrelated weather forecast for tomorrow.", title="Weather")

print(cc.navigate("What fortress is in the childhood town of the Helios Observatory architect?", max_k=None))
# ['s1', 's2', 's3']
```

---

## Benchmark Results (With Strong Baselines & Latency Cost)

All experiments run on single-threaded CPU with pure Python `int` arithmetic (no floats, no embeddings, no online LLM calls):

| Benchmark | Scale | CoreCompass (All-Hops@5) | Strong Baseline | Trade-off / Notes |
|---|---:|---|---|---|
| **MuSiQue-Ans v1.0 Dev** (all questions, 17–20 passages/Q) | **2,417 Qs** | **49.40%** (`1,194 / 2,417`)<br>2H `64.2%` · 3H `37.9%` · 4H `25.2%` | **2-hop PRF-BM25:** `40.63%` (`982 / 2,417`)<br>Paired: **470 unique wins vs 258 unique losses** (net **+212** Qs)<br>Single-hop BM25: `12.8%` | Median latency **`5.82 ms`** vs `0.95 ms` (`6.10×` slower than PRF-BM25); 4-hop still misses `303 / 405` Qs |
| **MuSiQue-Ans v1.0 Dev (100% Title-Free)** | **2,417 Qs** | **36.3%** (2H `50.6%` · 3H `25.1%` · 4H `13.3%`) | Single-hop BM25 (with titles): `12.8%` | Median `3.28 ms/Q`; spontaneous directed bridges without titles |
| **Synthetic Multi-File Codebase Tasks** (`peft` + `accelerate` + `huggingface_hub`) | 505 files / 185K LOC (60 Qs) | **Both@5 `96%`** (Entry `100%`, Hidden Dep `96%`) | BM25: `30%` | `188 ms` total for 60 queries; uses explicit AST import links |

> **Why we highlight the `258` unique losses alongside the `470` unique wins:** On MuSiQue-Ans, `CompassCore` and 2-hop PRF-BM25 fail on different subsets (an oracle combining both would reach `1,452 / 2,417`). Showing both numbers makes the boundary between lexical expansion and integer bridge closure transparent.

---

## How It Works

1. **Integer Bit-Length Algebra (`bit_algebra.py`)**: Replaces floating-point IDF/BM25 weights with shift-invariant integer bit-length differences $\Delta_{\mathrm{bit}}^{(2)}(A, B) = \mathrm{bit\_length}(\max(1, A)^4) - \mathrm{bit\_length}(\max(1, B)^4)$, `uint64`-safe up to $N = 10^{12}$ (formalized in Lean 4 `T1–T2`, `T11`).
2. **Directed Bridge Induction (`compass.py`)**: Uses titles or AST import edges when available; in title-free mode, induces directed bridges from pairwise co-occurrence locks and integer term-frequency asymmetry.
3. **Monotone Halting (`max_k=None`)**: Expands candidate chains while minimizing a discrete dual-potential objective $\Phi(t) = |R_t| + (C(\mathrm{Opened}_t) - 1)$ (`T4`, `T8`), halting autonomously when no further residual coverage gain exists.

---

## Limitations & Scientific Boundaries

- **Purely Lexical / Structural**: Cannot bridge pure semantic synonyms with zero surface-form overlap (e.g., *"god of the underworld"* $\to$ *"Osiris"*); see Theorem `T12` in [`AprioriCore`](https://github.com/aeuowei-web/AprioriCore).
- **Multi-Hop Retrieval ≠ Causal Inference**: Bridges connect evidence passages via lexical and graph structure; they do not perform statistical causal identification.
- **Latency Overhead**: Computing multi-hop bridge closures takes ~`6.1×` the wall time of 2-hop PRF-BM25 on CPU.
- **Verification Scope**: Numbers above are from in-lab reproducible evaluations; external independent replication and head-to-head dense-retriever comparisons on new corpora are welcome.

---

## Related Repositories

| Repository | Role |
|---|---|
| **`CompassCore`** *(this repo)* | Standalone pure-integer multi-hop evidence retriever |
| **[`FilterCore`](https://github.com/aeuowei-web/FilterCore)** | Standalone zero-GPU pure-integer corpus quality filter & residual deduplicator |
| **[`MemoryCore`](https://github.com/aeuowei-web/MemoryCore)** | Immutable 2-table SQLite ledger (`CoreStore`) & pure-integer long-term memory SDK |
| **[`AprioriCore`](https://github.com/aeuowei-web/AprioriCore)** | Foundational theory & Lean 4 machine-checked proofs (`T1–T40`, 85 theorems, zero `sorry`) |

## License

Licensed under the [Apache License, Version 2.0](LICENSE).
