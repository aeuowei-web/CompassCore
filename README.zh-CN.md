# CompassCore（多跳证据罗盘）

**零浮点、零 GPU、纯 Python 标准库的整数位代数多跳证据检索器。**

[English README](README.md) · [历史 60 题下游问答实验记录](logs/bench_corecompass_musique_60.md) · [Lean 4 形式化证明（`AprioriCore` · `T1–T40`）](https://github.com/aeuowei-web/AprioriCore/blob/main/proofs/README.md)

**作者：** Taoli & Gemini · **协议：** [Apache-2.0](LICENSE) · **Python 导入名：** `corecompass`

---

## 10 秒快速体验（零外部依赖）

仅需 Python 3.10+（纯标准库，无需联网、无需 GPU、无需下载模型）：

```bash
python examples/quickstart.py
python -m unittest discover -s tests -v
```

预期输出：

```text
Query: What fortress is in the childhood town of the Helios Observatory architect?
Autonomous Bridge Chain: ['s1', 's2', 's3']
```

---

## 基准成绩（含强基线与延迟代价）

全部测试在单线程纯 CPU 下以 Python `int` 运算完成（无浮点、无向量、无在线大模型调用）：

| 基准测试 | 规模 | CoreCompass（All-Hops@5） | 强基线对照 | 耗时与边界说明 |
|---|---:|---|---|---|
| **MuSiQue-Ans v1.0 开发集**（全量，每题 17–20 段） | **2,417 题** | **49.40%**（`1,194 / 2,417`）<br>2 跳 `64.2%` · 3 跳 `37.9%` · 4 跳 `25.2%` | **两跳 PRF-BM25：** `40.63%`（`982 / 2,417`）<br>配对：**仅我找齐 470 vs 仅对手找齐 258**（净增 **+212** 题）<br>单跳 BM25：`12.8%` | 中位耗时 **`5.82 ms`** vs `0.95 ms`（约 **`6.10×`**）；4 跳仍漏 `303 / 405` 题 |
| **MuSiQue-Ans v1.0（100% 无标题）** | **2,417 题** | **36.3%**（2 跳 `50.6%` · 3 跳 `25.1%` · 4 跳 `13.3%`） | 带标题单跳 BM25：`12.8%` | 中位 `3.28 ms/题`；无标题下自动诱导有向桥 |
| **真实代码库合成定位任务**（`peft` + `accelerate` + `huggingface_hub`） | 505 文件 / 18.5 万行（60 题） | **Both@5 `96%`**（入口 `100%`，隐藏依赖 `96%`） | BM25：`30%` | 60 题总计 `188 ms`；显式利用 AST 导入边 |

> **为什么把 `258` 道独负与 `470` 道独胜并列？** 在 MuSiQue-Ans 上，`CompassCore` 与两跳 PRF-BM25 失误在不同的题目上（事后合并上界可达 `1,452 / 2,417`）。同时公开两者，是为了诚实呈现纯整数桥接闭合与词法扩展各自的能力边界。

---

## 工作原理与局限（Limitations）

- **纯整数位长差代数（`bit_algebra.py`）**：以位移不变的整数位长差 $\Delta_{\mathrm{bit}}^{(2)}(A, B)$ 替代浮点权重（`uint64` 安全至 $N = 10^{12}$，Lean 4 `T1–T2, T11`）；配合双势能单调停机 $\Phi(t) = |R_t| + (C(\mathrm{Opened}_t) - 1)$（`T4, T8`）实现无固定 `max_k` 自主停机。
- **词面/结构边界（`T12`）**：无法跨越零词面重叠的纯语义同义鸿沟（如“古埃及冥界之神” $\to$ “Osiris”）。
- **多跳证据检索 $\ne$ 因果识别**：本库构建的是词面与图结构上的证据链，不执行统计学因果推断。
- **验证范围**：以上为实验室内可复算结果，欢迎外部团队在新语料上与现代稠密检索器独立复现对比。

---

## 关联仓库

- **`CompassCore`**（本仓）：纯整数多跳证据检索器
- **[`FilterCore`](https://github.com/aeuowei-web/FilterCore)**：零 GPU 纯整数语料质量过滤与残差去重器
- **[`MemoryCore`](https://github.com/aeuowei-web/MemoryCore)**：2 表 7 列不可变 SQLite 底账（`CoreStore`）与长记忆 SDK
- **[`AprioriCore`](https://github.com/aeuowei-web/AprioriCore)**：基础理论与 Lean 4 机器证明（`T1–T40`，85 条定理零 `sorry`）

## 开源协议

基于 [Apache License 2.0](LICENSE) 开源。
