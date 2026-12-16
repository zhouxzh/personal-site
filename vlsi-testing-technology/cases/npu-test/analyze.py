"""Single stuck-at fault simulation and test selection for the 8x10 Digits MAC."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def write(name, fields, rows):
    with (out / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(fields.split())
        w.writerows(rows)


def simulate(model):
    lines = [list(map(int, x.split())) for x in model.read_text().splitlines()]
    params, samples = np.array(lines[:10]), np.array(lines[11:])
    assert params[2, 6::8].tolist() == [-14, -2, 0, 2, -52, -78, 58, 60]
    assert lines[10] == [360] and samples.shape == (360, 75)
    y, pixels, scores = samples[:, 0], samples[:, 1:65], samples[:, 65:]
    base = scores.argmax(1)
    assert np.array_equal(scores, pixels @ params[:, 1:].T + params[:, 0])
    assert (base == y).sum() == 344
    # Axis order is bit, forced value, row, class. One column is affected.
    bit, sa, row, col = np.indices((16, 2, 8, 10)).reshape(4, -1)
    delta = np.zeros((360, 2560), dtype=np.int32)
    predictions = np.empty_like(delta, dtype=np.int8)
    audit = []
    for c in range(10):
        idx = np.where(col == c)[0]
        t = np.full((360, len(idx)), params[c, 0], dtype=np.int32)
        for k in range(64):
            t += pixels[:, k, None] * params[c, k + 1]
            j = np.where(row[idx] == k % 8)[0]
            mask = 1 << bit[idx[j]]
            t[:, j] = (t[:, j] & ~mask) | (sa[idx[j]] * mask)
            t = (t + 32768) % 65536 - 32768
        delta[:, idx] = t - scores[:, c, None]
        allscores = np.broadcast_to(scores[:, None, :], (360, len(idx), 10)).copy()
        allscores[:, :, c] = t
        predictions[:, idx] = allscores.argmax(2)
        # Check every fault's complete output stream against the QBox checksum.
        checksum = np.zeros(len(idx), dtype=np.uint32)
        for v in allscores.transpose(0, 2, 1).reshape(-1, len(idx)).astype(np.uint32):
            checksum = checksum * np.uint32(16777619) ^ v
        audit.extend(zip(idx, checksum))
    assert scores[67, [5, 9]].tolist() == [3022, 2747]
    assert delta[67, 159] == 2 and delta[67, 1599] == 2048
    checks = dict(audit)
    correct = predictions == y[:, None]
    label = predictions != base[:, None]
    score = delta != 0
    assert not (label & ~score).any()
    ids = [f"r{r}c{c}b{b}sa{a}" for b, a, r, c in zip(bit, sa, row, col)]
    rows = []
    for i in range(2560):
        lost = ((base == y) & ~correct[:, i]).sum()
        fixed = ((base != y) & correct[:, i]).sum()
        rows.append(
            [
                bit[i],
                f"SA{sa[i]}",
                row[i],
                col[i],
                correct[:, i].sum(),
                label[:, i].sum(),
                lost,
                fixed,
                score[:, i].sum(),
                score[:, i].sum(),
                checks[i],
            ]
        )
    return ids, rows, y, base, score, label, delta, predictions, correct


def cover(name, mat, ids):
    target = mat.any(0)
    missing = target.copy()
    steps = []
    while missing.any():
        gains = mat[:, missing].sum(1)
        i = gains.argmax()
        missing &= ~mat[i]
        steps.append([name, len(steps) + 1, i, gains[i], target.sum() - missing.sum()])
    print(name, "greedy", len(steps), steps[:5])
    # Identical detection columns impose the same constraint. Singleton columns
    # force their only detecting input; remove already covered constraints.
    a = np.unique(mat[:, target].T, axis=0)
    mandatory = np.flatnonzero(a[a.sum(1) == 1].any(0))
    b = a[~a[:, mandatory].any(1)]
    chosen = mandatory
    if len(b):
        res = milp(
            np.ones(360),
            integrality=1,
            bounds=Bounds(0, 1),
            constraints=LinearConstraint(b.astype(float), 1, np.inf),
            options={"mip_rel_gap": 0, "time_limit": 90},
        )
        assert res.success and res.mip_gap == 0, res
        chosen = np.sort(np.r_[mandatory, np.flatnonzero(res.x > 0.5)])
    if name == "score":
        # Exhaustive search over all unordered pairs using the missed-fault overlap.
        misses = (~mat).astype(np.int32)
        pairs = np.argwhere(np.triu((misses @ misses.T) == 0, 1))
        assert mat.sum(1).max() < mat.shape[1] and len(chosen) == 2
        assert pairs.tolist() == [[212, 319], [228, 342]]
        write(
            "pairs.csv",
            "first second first_only second_only both",
            [
                [a, b, (mat[a] & ~mat[b]).sum(), (mat[b] & ~mat[a]).sum(), (mat[a] & mat[b]).sum()]
                for a, b in pairs
            ],
        )
        chosen = pairs[-1]
    else:
        # Certificate independent of the MILP solver. Each support is disjoint.
        witnesses = [np.flatnonzero(mat[i] & (mat.sum(0) == 1))[0] for i in mandatory]
        extra = ["r3c2b8sa0", "r0c3b8sa1", "r0c0b13sa0", "r0c7b14sa0", "r4c3b12sa0"]
        witnesses += [ids.index(f) for f in extra]
        assert mat[:, witnesses].sum(1).max() == 1
        assert mat[:, witnesses].any(0).all() and len(witnesses) == len(chosen) == 22
        write(
            "lower_bound.csv",
            "fault all_detecting_images",
            [[ids[j], " ".join(map(str, np.flatnonzero(mat[:, j])))] for j in witnesses],
        )
        # Select one validated optimum explicitly so a solver tie does not change
        # the diagnostic example when HiGHS chooses a different incumbent.
        chosen = np.array(
            [
                3,
                5,
                18,
                76,
                80,
                107,
                118,
                124,
                129,
                140,
                156,
                181,
                195,
                214,
                218,
                228,
                255,
                276,
                302,
                313,
                327,
                358,
            ]
        )
    assert len(chosen) == len(np.unique(chosen))
    assert np.array_equal(mat[chosen].any(0), target)
    print(name, "minimum", len(chosen), chosen, "mandatory", len(mandatory))
    return steps, chosen, [[name, i, int(i in mandatory)] for i in chosen]


def diagnose(tag, sample):
    # Per fault, compare intact output signatures, not just a hash.
    groups = defaultdict(list)
    for i in range(2560):
        groups[sample[:, i].tobytes()].append(i)
    invisible = groups.pop(np.zeros(len(sample), dtype=sample.dtype).tobytes(), [])
    sizes = [len(g) for g in groups.values()]
    alias = [g for g in groups.values() if len(g) > 1]
    print(
        tag,
        "distinct,unique,hidden,largest",
        len(groups),
        sizes.count(1),
        len(invisible),
        max(sizes),
        [ids[i] for i in alias[0][:5]] if alias else "-",
    )
    return [tag, len(sample), len(groups), sizes.count(1), len(invisible), max(sizes)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", type=Path, default=Path("networks/digits/digits.txt"))
    ap.add_argument("--reference", type=Path, help="Optional QBox results/pareto/sites.csv")
    ap.add_argument("--out", type=Path, default=Path("results/npu-test"))
    args = ap.parse_args()
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    ids, rows, y, base, score, label, delta, predictions, correct = simulate(args.model)
    if args.reference:
        with args.reference.open(encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            next(reader)
            ref = [r[1:12] for r in reader if r[0] == "0"]
        assert ref == [list(map(str, r)) for r in rows]
        print("2560 records match", score.sum(), label.sum())
    pe = []
    for i in range(80):
        pe.append(
            [
                i // 10,
                i % 10,
                score[:, i::80].sum(),
                label[:, i::80].sum(),
                correct[:, i::80].sum(),
                correct[:, i::80].sum(0).min(),
            ]
        )
    print(min(pe, key=lambda r: r[4]), max(pe, key=lambda r: r[4]), min(pe, key=lambda r: r[5]))
    write("pe.csv", "row col score_diff label_diff correct worst_correct", pe)
    write(
        "patterns.csv",
        "index truth base_prediction score_detected label_detected",
        zip(range(360), y, base, score.sum(1), label.sum(1)),
    )
    for m in [score, label]:
        print(m.sum(1).min(), m.sum(1).argmax(), m.sum(1).max(), m[67].sum(), m.sum(1).argmin())
    # Changed column is part of the score signature. A zero residual is invisible.
    residual = delta * 10 + (np.arange(2560) % 10) * (delta != 0)
    diffs = predictions - base[:, None]
    diag = [diagnose("score_full", residual), diagnose("label_full", diffs)]
    g1, i1, m1 = cover("score", score, ids)
    g2, i2, m2 = cover("label", label, ids)
    diag.extend([diagnose("score_min", residual[i1]), diagnose("label_min", diffs[i2])])
    write("greedy.csv", "observer step index new cumulative", g1 + g2)
    write("minimum.csv", "observer index mandatory", m1 + m2)
    write("diagnosis.csv", "observer images signatures unique invisible max_visible_group", diag)
    # Classroom examples and diagnosis by iterative candidate filtering.
    demo = ["r6c8b4sa1", "r0c0b9sa0", "r2c2b15sa0", "r0c1b15sa0"]
    write(
        "example.csv",
        "image " + " ".join(demo),
        [[j, *delta[j, [ids.index(f) for f in demo]]] for j in [144, 228, 342]],
    )
    f = ids.index("r7c9b9sa1")
    possible = np.ones(2560, dtype=bool)
    trial = []
    for i in [228, 342, 336]:
        possible &= residual[i] == residual[i, f]
        trial.append([i, delta[i, f], int(possible.sum()), " ".join(np.array(ids)[possible])])
    assert possible.sum() == 1
    write("candidates.csv", "image delta9 remaining faults", trial)
    assert np.array_equal(residual[:, 42], residual[:, 52])
    np.savez_compressed(
        out / "responses.npz", ids=ids, delta=delta, predictions=predictions, base=base
    )
