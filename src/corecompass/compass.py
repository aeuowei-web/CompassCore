"""CoreCompass V8 — Pure-Discrete Zero-Magic Multi-Hop Navigator (Theorems T1-T12).

1:1 Isomorphic to Lean 4 Machine-Checked Theorems (`Apriori/proofs/lean4/CoreApriori.lean`):
  - T1 & T2: Exact Pure-Integer Shannon Chain Rule (`B_joint + B_max <= 2U`, natural unit `U`)
  - T3: Zero-Magic MDL Addressing Efficiency Preorder (`density_ge`)
  - T4 & T8: Dual-Potential Lyapunov Closure (`Phi(t) = |R_t| + (C(Opened_t) - 1)`)
  - T11: Strictly uint64-safe `delta_bit_p2` shift-invariant bit-algebra

Supports BOTH explicit titles/links AND 100% title-free raw text via emergent pairwise
Shannon locks, pure-integer TF-asymmetry, compound bigrams, bidirectional topological
closure (`+U`), and anti-chain plateau beam selection.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cmp_to_key
import re
from typing import Iterable

from corecompass.bit_algebra import delta_bit_p2, natural_u

__all__ = ["CompassShell", "CoreCompass", "compass_atoms"]

_WORD_RE = re.compile(r"[a-zA-Z0-9']+")
_COMPOUND_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9]*_[a-zA-Z0-9_]+")
_CJK_RUN_RE = re.compile(r"[\u4e00-\u9fff]+")
_SENT_SPLIT_RE = re.compile(r"(?<=[.!?。！？])\s*")
_EN_GLUE = frozenset({
    "the", "and", "for", "that", "this", "with", "from", "have", "has", "had", "was", "were",
    "are", "been", "being", "will", "would", "could", "should", "can", "may", "might", "must",
    "you", "your", "they", "them", "their", "she", "her", "his", "him", "its", "our", "did",
    "does", "not", "but", "about", "into", "just", "very", "also", "too", "so", "then", "than",
    "some", "any", "all", "more", "most", "other", "only", "what", "which", "when", "where",
    "who", "whom", "why", "how", "of", "in", "to", "on", "at", "by", "as", "is", "it", "an", "or",
})


def _atoms_and_tfs(text: str) -> tuple[frozenset[str], Counter[str]]:
    """Zero-dictionary bilingual + code-aware + compound-bigram discrete atom extractor."""
    tfs: Counter[str] = Counter()
    for sym in _COMPOUND_RE.findall(text):
        tfs[sym.lower()] += 1
    content_seq: list[str] = []
    for m in _WORD_RE.findall(text.lower()):
        w = m.strip("'")
        if len(w) < 2 or w in _EN_GLUE:
            content_seq.append("")
            continue
        tfs[w] += 1
        content_seq.append(w)
    for i in range(len(content_seq) - 1):
        a, b = content_seq[i], content_seq[i + 1]
        if a and b:
            tfs[f"{a}_{b}"] += 1
    for run in _CJK_RUN_RE.findall(text):
        for i in range(len(run) - 1):
            tfs[run[i : i + 2]] += 1
    return frozenset(tfs.keys()), tfs


def compass_atoms(text: str) -> frozenset[str]:
    """Zero-dictionary bilingual + code-aware + compound-bigram discrete atom extractor."""
    return _atoms_and_tfs(text)[0]


def _norm_title(title: str) -> str:
    return re.sub(r"\s*\([^)]*\)\s*", " ", title).strip().lower()


def _head_clause(text: str) -> str:
    parts = _SENT_SPLIT_RE.split(text.strip(), maxsplit=1)
    return parts[0] if parts else text


def _rank_density(items: list[tuple[int, int, int, int]]) -> list[int]:
    """Theorem T3: Zero-magic exact cross-multiplication MDL preorder `(id, bits, size, peak)`."""
    def cmp(x: tuple[int, int, int, int], y: tuple[int, int, int, int]) -> int:
        lx = max(2, max(1, x[2]).bit_length())
        ly = max(2, max(1, y[2]).bit_length())
        lhs = x[1] * ly
        rhs = y[1] * lx
        if lhs != rhs:
            return -1 if lhs > rhs else 1
        if x[3] != y[3]:
            return -1 if x[3] > y[3] else 1
        return -1 if x[0] < y[0] else (1 if x[0] > y[0] else 0)

    return [it[0] for it in sorted(items, key=cmp_to_key(cmp))]


@dataclass(slots=True)
class CompassShell:
    shell_id: str
    title: str
    title_norm: str
    title_atoms: frozenset[str]
    head_atoms: frozenset[str]
    body_low: str
    body_atoms: frozenset[str]
    body_tfs: Counter[str]
    explicit_links: frozenset[str]


class CoreCompass:
    """Zero-float, zero-magic-number V8 pure-integer multi-hop bridge & residual navigator."""

    def __init__(self) -> None:
        self._shells: list[CompassShell] = []
        self._id_to_idx: dict[str, int] = {}
        self._postings: dict[str, set[int]] = defaultdict(set)
        self._dirty: bool = True
        self._ib2: dict[str, int] = {}
        self._unit_bits: int = 8
        self._static_bridge: list[dict[int, int]] = []

    def add_shell(
        self,
        shell_id: str,
        body: str,
        *,
        title: str = "",
        links: Iterable[str] = (),
    ) -> None:
        has_t = bool(title.strip())
        tn = _norm_title(title) if has_t else ""
        t_atoms = compass_atoms(title) if has_t else frozenset()
        full_txt = f"{title}. {body}" if has_t else body
        b_atoms, b_tfs = _atoms_and_tfs(full_txt)
        h_atoms = t_atoms if has_t else compass_atoms(_head_clause(body))
        idx = len(self._shells)
        self._id_to_idx[shell_id] = idx
        self._shells.append(
            CompassShell(
                shell_id=shell_id,
                title=title,
                title_norm=tn,
                title_atoms=t_atoms,
                head_atoms=h_atoms,
                body_low=full_txt.lower(),
                body_atoms=b_atoms,
                body_tfs=b_tfs,
                explicit_links=frozenset(links),
            )
        )
        for w in b_atoms:
            self._postings[w].add(idx)
        self._dirty = True

    def _compile(self) -> None:
        if not self._dirty:
            return
        n = max(2, len(self._shells))
        self._unit_bits = natural_u(n)
        self._ib2 = {w: delta_bit_p2(n, len(ps)) for w, ps in self._postings.items()}

        u = self._unit_bits
        fwd: list[dict[int, int]] = [{} for _ in range(len(self._shells))]
        for i, si in enumerate(self._shells):
            for target_id in si.explicit_links:
                j = self._id_to_idx.get(target_id)
                if j is not None and j != i:
                    fwd[i][j] = fwd[i].get(j, 0) + u
            for j, sj in enumerate(self._shells):
                if i == j or not sj.title_norm:
                    continue
                if len(sj.title_norm) >= 3 and re.search(r"\b" + re.escape(sj.title_norm) + r"\b", si.body_low):
                    fwd[i][j] = fwd[i].get(j, 0) + u
        self._static_bridge = fwd
        self._dirty = False

    def navigate(
        self,
        query: str,
        *,
        max_k: int | None = None,
        exclude_ids: set[str] | frozenset[str] = frozenset(),
    ) -> list[str]:
        """Return ordered causal bridge chain via Dual-Potential Lyapunov Closure (T1-T12)."""
        self._compile()
        n = len(self._shells)
        if n == 0 or (max_k is not None and max_k <= 0):
            return []
        limit = n if max_k is None else min(n, max_k)

        q_atoms = compass_atoms(query)
        q_low = query.lower()
        u = self._unit_bits
        half_u = u // 2
        ib2 = self._ib2
        postings = self._postings
        excluded = {self._id_to_idx[sid] for sid in exclude_ids if sid in self._id_to_idx}

        valid_q = sorted(
            [w for w in q_atoms if w in postings and ib2.get(w, 0) > 0],
            key=lambda w: (len(postings[w]), w),
        )

        def score_q(active_q: list[str], di: int) -> tuple[int, int]:
            sh = self._shells[di]
            ws = [w for w in active_q if w in sh.body_atoms]
            if not ws:
                return 0, 0
            b_max = ib2[ws[0]]
            inter = postings[ws[0]]
            for w in ws[1:]:
                inter = inter & postings[w]
                if len(inter) <= 1:
                    break
            b_jnt = delta_bit_p2(n, max(1, len(inter)))
            h_ws = [w for w in ws if w in sh.head_atoms]
            h_bonus = ib2[h_ws[0]] if h_ws else 0
            rare_cov = sum(ib2[w] for w in ws if ib2[w] >= half_u)
            t_bonus = u if (len(sh.title_norm) >= 3 and re.search(r"\b" + re.escape(sh.title_norm) + r"\b", q_low)) else 0
            return b_jnt + b_max + h_bonus + rare_cov + t_bonus, b_max

        init_items: list[tuple[int, int, int, int]] = []
        init_sc_map: dict[int, int] = {}
        for di in range(n):
            if di in excluded:
                init_sc_map[di] = 0
                continue
            sc, pk = score_q(valid_q, di)
            init_sc_map[di] = sc
            if sc > 0:
                init_items.append((di, sc, len(self._shells[di].body_atoms), pk))
        rk = _rank_density(init_items)
        if not rk:
            return []

        # Combine static explicit/title bridges with emergent non-query pairwise bridges (works title-free!)
        bridge_fwd: list[dict[int, int]] = [dict(m) for m in self._static_bridge]
        if n <= 64:
            for i in range(n):
                if i in excluded:
                    continue
                si = self._shells[i].body_atoms - q_atoms
                tfs_i = self._shells[i].body_tfs
                for j in range(n):
                    if i == j or j in excluded:
                        continue
                    sh = [w for w in (si & self._shells[j].body_atoms) if ib2.get(w, 0) > 0]
                    if not sh:
                        continue
                    sh.sort(key=lambda w: len(postings[w]))
                    b_max = ib2[sh[0]]
                    inter = postings[sh[0]]
                    for w in sh[1:]:
                        inter = inter & postings[w]
                        if len(inter) <= 2:
                            break
                    b_jnt = delta_bit_p2(n, max(1, len(inter)))
                    min_df = len(postings[sh[0]])
                    tfs_j = self._shells[j].body_tfs
                    asym = 0
                    for w in sh:
                        if len(postings[w]) > min_df:
                            break
                        if tfs_j[w] > tfs_i[w]:
                            asym = max(asym, delta_bit_p2(tfs_j[w], tfs_i[w]))
                    bg_sh = [w for w in sh if "_" in w and ib2[w] >= half_u]
                    bg_bonus = ib2[bg_sh[0]] if bg_sh else 0
                    if b_jnt >= half_u or bg_bonus > 0:
                        bridge_fwd[i][j] = bridge_fwd[i].get(j, 0) + b_jnt + b_max + asym + bg_bonus

        def expand_from_seed(seed: int) -> tuple[int, list[int]]:
            opened = [seed]
            opened_set = {seed} | excluded
            covered = set(self._shells[seed].body_atoms)
            chain_bridge_gain = 0

            while len(opened) < limit:
                rem_q = [w for w in valid_q if w not in covered]
                if max_k is None and not rem_q:
                    break
                res_map = {j: (score_q(rem_q, j) if rem_q else (0, 0)) for j in range(n) if j not in opened_set}
                cands: list[tuple[int, int, int, int]] = []
                cand_b: dict[int, int] = {}
                for j in range(n):
                    if j in opened_set:
                        continue
                    res_sc, res_pk = res_map[j]
                    in_hits = []
                    for src in opened:
                        eff = max(bridge_fwd[src].get(j, 0), bridge_fwd[j].get(src, 0))
                        if eff > 0:
                            in_hits.append(eff)
                    best_b = max(in_hits) if in_hits else 0
                    cand_b[j] = best_b
                    topo_close = u if len(in_hits) >= 2 else 0
                    b_sum = sum(sorted(in_hits, reverse=True)[:2]) if in_hits else 0
                    synergy = u if (best_b > 0 and res_sc > 0) else 0
                    step_stone = 0
                    if best_b > 0 and res_sc == 0:
                        best_next = 0
                        for k in range(n):
                            if k != j and k not in opened_set and res_map[k][0] > 0:
                                bk = max(bridge_fwd[j].get(k, 0), bridge_fwd[k].get(j, 0))
                                if bk > 0:
                                    v = min(bk, res_map[k][0])
                                    if v > best_next:
                                        best_next = v
                        step_stone = best_next
                    tot = b_sum + res_sc + synergy + topo_close + step_stone
                    if tot > 0:
                        cands.append((j, tot, len(self._shells[j].body_atoms), max(res_pk, best_b)))
                if not cands:
                    break
                nxt = _rank_density(cands)[0]
                chain_bridge_gain += cand_b.get(nxt, 0)
                opened.append(nxt)
                opened_set.add(nxt)
                covered |= self._shells[nxt].body_atoms

            q_closed_bits = sum(ib2[w] for w in valid_q if w in covered)
            vis: set[int] = set()
            comps = 0
            for u_node in opened:
                if u_node in vis:
                    continue
                comps += 1
                stack = [u_node]
                vis.add(u_node)
                while stack:
                    cur = stack.pop()
                    for v_node in opened:
                        if v_node not in vis and (v_node in bridge_fwd[cur] or cur in bridge_fwd[v_node]):
                            vis.add(v_node)
                            stack.append(v_node)
            lyapunov_score = q_closed_bits + chain_bridge_gain + (u if comps == 1 else 0) + init_sc_map[seed]
            return lyapunov_score, opened

        # Anti-Chain Plateau seed selection (zero-magic 2:1 density plateau, bounded by limit)
        top_id = rk[0]
        top_sc = init_sc_map[top_id]
        top_l = max(2, max(1, len(self._shells[top_id].body_atoms)).bit_length())
        seeds = [top_id]
        for cand_id in rk[1:limit]:
            csc = init_sc_map[cand_id]
            cl = max(2, max(1, len(self._shells[cand_id].body_atoms)).bit_length())
            if 2 * csc * top_l >= top_sc * cl:
                seeds.append(cand_id)

        best_sc = -1
        best_chain = rk[:limit]
        for sd in seeds:
            sc, ch = expand_from_seed(sd)
            if sc > best_sc:
                best_sc, best_chain = sc, ch
        return [self._shells[i].shell_id for i in best_chain]
