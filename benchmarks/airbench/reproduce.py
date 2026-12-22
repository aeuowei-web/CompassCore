"""Rebuild the 11 English long-doc rankings locally. No submissions or authentication."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.parse import quote
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1].joinpath("src")))
from corecompass.atomstemchar4 import AtomStemChar4


def read_input(record, root, download):
    _, name, kind = record["file"].split("/")
    path = root.joinpath(record["domain"], name, kind)
    missing = not path.is_file()
    if missing and download:
        url = "https://huggingface.co/datasets/{source}/resolve/{revision}/".format(**record)
        with urlopen(url + quote(record["file"]), timeout=90) as response:
            raw = response.read(record["bytes"] + 1)
    elif missing:
        raise FileNotFoundError(f"{path} missing. See README for --download.")
    else:
        raw = path.read_bytes()
    if sha256(raw).hexdigest() != record["sha256"]:
        raise ValueError(f"input checksum mismatch: {path}")
    if missing:
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as stream:
            stream.write(raw)
    rows = [json.loads(line) for line in raw.splitlines()]
    pairs = {row["id"]: row["text"] for row in rows}
    if len(pairs) != len(rows) or len(rows) != record["rows"]:
        raise ValueError(f"duplicate IDs or unexpected count: {path}")
    return pairs


def run(job):
    domain, name, files, args, filename, expected = job
    docs = read_input(files["corpus.jsonl"], args.input, args.download)
    queries = read_input(files["test_queries.jsonl"], args.input, args.download)
    index = AtomStemChar4(docs)
    data = dict(model_name="CompassCore-v1-AtomStemChar4", reranker_name="NoReranker",
                benchmark_version="AIR-Bench_24.05", task_type="long-doc", domain=domain,
                language="en", dataset_name=name, split="test")
    data["search_results"] = {
        qid: {did: len(docs) - i for i, did in enumerate(index.rank(q, 1000))}
        for qid, q in queries.items()
    }
    raw = (json.dumps(data, separators=(",", ":")) + "\n").encode("ascii")
    digest = sha256(raw).hexdigest()
    if digest != expected:
        raise ValueError(f"ranking mismatch for {filename}: {digest} != {expected}")
    if args.output:
        path = args.output.joinpath(filename)
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as stream:
            stream.write(raw)
    return filename, len(queries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="local dataset root")
    parser.add_argument("--download", action="store_true", help="fetch missing public inputs only")
    parser.add_argument("--output", type=Path, help="optional empty output directory")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    groups = {}
    for record in json.loads(HERE.joinpath("inputs.json").read_bytes()):
        _, name, kind = record["file"].split("/")
        groups.setdefault((record["domain"], name), {})[kind] = record
    hashes = json.loads(HERE.joinpath("expected.json").read_bytes())
    jobs = []
    for (domain, name), files in sorted(groups.items()):
        filename = f"long-doc/{domain}/en_{name}_test.json"
        jobs.append((domain, name, files, args, filename, hashes.pop(filename)))
    if hashes or len(jobs) != 11:
        raise ValueError("expected exactly 11 paired sets")
    count = 0
    with ProcessPoolExecutor(args.jobs) as pool:
        for filename, n in pool.map(run, jobs):
            print("PASS", filename, n, flush=True)
            count += n
    if count != 3757:
        raise ValueError("query count mismatch")
    print("Verified 11/11 ranking files,", count, "queries")


if __name__ == "__main__":
    main()
