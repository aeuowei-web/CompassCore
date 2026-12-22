# CompassCore（多跳证据罗盘）

**零浮点、零 GPU、纯 Python 标准库的整数位代数多跳证据检索器。**

[English README](README.md) · [历史 60 题下游问答实验记录](logs/bench_corecompass_musique_60.md)

**作者：** Taoli & Gemini · **协议：** [Apache-2.0](LICENSE) · **Python 导入名：** `corecompass`

## 复现 AIR-Bench #661

[三路检索器与复现命令](benchmarks/airbench/README.md) · 英文长文档 Recall@10 **55.12%**，官方 BM25 为 53.09%。参赛版使用原词、词干和词内四字符片段融合，关闭多跳导航。离线示例见 `python examples/long_doc.py`。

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

- **整数权重**。工程实现保留最高 15 位，计算四次幂位长并补偿移位。输入 46341 和 46340 时，截断结果为 0，精确定义为 1。参赛各组最大文档数为 5,049，文档频次权重未触发截断。
- **词面/结构边界（`T12`）**：无法跨越零词面重叠的纯语义同义鸿沟（如“古埃及冥界之神” $\to$ “Osiris”）。
- **多跳证据检索 $\ne$ 因果识别**：本库构建的是词面与图结构上的证据链，不执行统计学因果推断。
- **验证范围**：以上为实验室内可复算结果，欢迎外部团队在新语料上与现代稠密检索器独立复现对比。

---

## 开源协议

基于 [Apache License 2.0](LICENSE) 开源。
