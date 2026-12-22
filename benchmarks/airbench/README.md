# Reproducing AIR-Bench #661 · 复现参赛排名

CompassCore-v1-AtomStemChar4 · AIR-Bench 24.05 · English Long Doc · Retrieval Only · NoReranker

[Official evaluation](https://huggingface.co/datasets/AIR-Bench/eval_results/commit/0e2fc5e290f27977b62c4a26001d0a8ebd35f43d) · [Scorecard](https://huggingface.co/Aeuowei/CompassCore-v1-AtomStemChar4) · [Data provider](https://github.com/AIR-Bench/AIR-Bench)

The official macro Recall@10 is **55.12%** across 11 English sets (3,757 queries). The published BM25 baseline scored 53.09%. Four separate development sets informed channel selection. The official evaluation service holds the test labels. This tool reconstructs and checks the submitted rankings without sending results anywhere.

## Run from the repository root

Python 3.10+ with the standard library. The tiny example needs no data or internet and prints `['b']`.

```sh
python -I -B -W error examples/long_doc.py
python -I -B -W error -m unittest discover -s tests -v
```

For the complete replay, review the upstream dataset terms first. The code license covers code only. To retrieve missing files from the pinned public Hugging Face revisions and verify all outputs in one command, use a separate local directory.

```sh
python -I -B -W error benchmarks/airbench/reproduce.py --input ../airbench-input --download
```

For offline use, provide the same files as `<input>/<domain>/<dataset_name>/{corpus,test_queries}.jsonl`. See [inputs.json](inputs.json) for source paths, revisions, lengths and hashes. Preserve original bytes and order. Remove the download flag. Use one worker for lower memory usage or add workers for throughput.

```sh
python -I -B -W error benchmarks/airbench/reproduce.py --input ../airbench-input --jobs 4
```

Expect `Verified 11/11 ranking files, 3757 queries`. Optionally add `--output ../airbench-rebuilt` to keep verified JSON files in a fresh directory. Existing output files are never overwritten. Each digest in [expected.json](expected.json) covers the uncompressed submission file including its final LF. Any mismatch exits nonzero. There is no submission client.

## Ranking contract

The original run used CompassCore revision `1e816126aa7f1defd84038e49d7022c0e6db4d4c` plus an external adapter. This checkout includes the [ranking path](../../src/corecompass/atomstemchar4.py). Use `from corecompass.atomstemchar4 import AtomStemChar4` and call `AtomStemChar4(documents).rank(question, k=10)`. The separate multi-hop navigator was disabled during evaluation.

1. Join hyphenated line breaks, apply NFKD and ASCII filtering, then lowercase. Build separate indexes for original atoms, lightly stemmed atoms and within-word character four-grams.
2. Each distinct query term contributes `(delta_bit_p2(N, df) * (1 << N.bit_length()) * tf) // (tf + 1)` per matching document. N is the corpus size. Normalize each nonempty score channel by its own positive peak using `(score << 18) // peak`, then sum equally.
3. Rank descending, retaining corpus order for ties. Export up to 1,000 documents per query with integer rank scores `N - zero_based_rank`. Serialize compact ASCII JSON in input order, followed by LF.

## 中文说明

在仓库根目录先运行小示例。完整复现可使用已有本地输入，只有显式指定 `--download` 才联网获取缺少的公开文件。请按上游许可使用数据。工具逐份比对 22 个输入文件与 11 个排名文件，任何摘要不符均会报错退出。官方测试分数请查主办方归档。本工具不读取测试标签、不提交成绩。三路融合适用于英文词面检索，独立于多跳导航器。
