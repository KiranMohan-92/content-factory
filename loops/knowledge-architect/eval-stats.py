#!/usr/bin/env python3
"""Statistical eval layer for the knowledge-architect loop. Deterministic — no LLM.

Parses STATE.md '## Run log' rows, computes per-lane success statistics, stamps the
current prompt versions (md5), and appends a snapshot to EVAL-HISTORY.md. Run rates
are statistical, not binary: the question is "how often does the lane succeed", and
whether that rate MOVES when the meta lane mutates a prompt (regression detection —
compare snapshots across prompt hashes).

Wired into run-meta.sh so every monthly meta review gets fresh numbers; run manually
any time: python3 eval-stats.py
"""
import hashlib, os, re, datetime

HERE = os.path.dirname(os.path.abspath(__file__))


def phash(name):
    p = os.path.join(HERE, name)
    if not os.path.exists(p):
        return "missing"
    return hashlib.md5(open(p, "rb").read()).hexdigest()[:8]


def parse_runs():
    runs = []
    state = open(os.path.join(HERE, "STATE.md")).read()
    m = re.search(r"## Run log\n(.*?)(\n## |\Z)", state, re.S)
    if not m:
        return runs
    for line in m.group(1).splitlines():
        if not re.match(r"\|\s*20\d\d-\d\d-\d\d\s*\|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        date, lane, rest = cells[0], cells[1].lower(), " | ".join(cells[2:])
        if "RUNNER-FAIL" in rest:
            status = "runner-fail"
        elif re.search(r"\bFAIL\b", rest):
            status = "fail"
        elif re.search(r"\bPASS\b", rest) or lane == "discovery":
            # discovery rows log work done ("added N"), which counts as success
            status = "pass"
        else:
            status = "unknown"
        ed = re.search(r"editor[:\s]*([0-9]+\.[0-9]+)", rest)
        # codex scores: prefer an explicit attempt sequence "8.8→9.1→8.8"; else only a
        # tightly-anchored "codex:9.1". Loose float-grabbing falsely matches threshold
        # mentions in prose ("never reached 9.5").
        seq = re.search(r"\(?([0-9]+\.[0-9]+(?:\s*→\s*[0-9]+\.[0-9]+)+)\)?", rest)
        if seq:
            cx = re.findall(r"[0-9]+\.[0-9]+", seq.group(1))
        else:
            m1 = re.search(r"codex[:\s]+([0-9]+\.[0-9]+)", rest)
            cx = [m1.group(1)] if m1 else []
        att = re.search(r"(\d+)\s*attempts?", rest)
        runs.append({
            "date": date, "lane": lane, "status": status,
            "editor": float(ed.group(1)) if ed else None,
            "codex_best": max(map(float, cx)) if cx else None,
            "attempts": int(att.group(1)) if att else None,
        })
    return runs


def lane_stats(runs, lane):
    rs = [r for r in runs if r["lane"] == lane]
    quality = [r for r in rs if r["status"] in ("pass", "fail")]
    passed = [r for r in quality if r["status"] == "pass"]
    eds = [r["editor"] for r in rs if r["editor"] is not None]
    cxs = [r["codex_best"] for r in rs if r["codex_best"] is not None]
    return {
        "runs": len(rs),
        "runner_fails": sum(1 for r in rs if r["status"] == "runner-fail"),
        "quality_runs": len(quality),
        "pass_rate": (len(passed) / len(quality)) if quality else None,
        "mean_editor": (sum(eds) / len(eds)) if eds else None,
        "mean_codex_best": (sum(cxs) / len(cxs)) if cxs else None,
    }


def fmt(v, pct=False):
    if v is None:
        return "–"
    return f"{v * 100:.0f}%" if pct else f"{v:.2f}"


def main():
    runs = parse_runs()
    today = datetime.date.today().isoformat()
    prod, disc = lane_stats(runs, "production"), lane_stats(runs, "discovery")
    hp, hd, hq = phash("PRODUCTION-PROMPT.md"), phash("DISCOVERY-PROMPT.md"), phash("QUALITY-BAR.md")

    hist = os.path.join(HERE, "EVAL-HISTORY.md")
    if not os.path.exists(hist):
        with open(hist, "w") as f:
            f.write(
                "# EVAL-HISTORY — statistical snapshots (appended by eval-stats.py)\n\n"
                "> One row per eval run. Compare rows across prompt-hash changes: if a hash\n"
                "> changed and pass-rate/scores dropped, the mutation regressed — revert it.\n"
                "> Rates are cumulative over the full run log (small-n early on; judge trends, not single rows).\n\n"
                "| date | prod runs | prod pass | prod editor μ | prod codex μ | disc runs | disc pass | PROD-PROMPT | DISC-PROMPT | QUALITY-BAR |\n"
                "|---|---|---|---|---|---|---|---|---|---|\n"
            )
    row = (f"| {today} | {prod['quality_runs']} | {fmt(prod['pass_rate'], True)} | {fmt(prod['mean_editor'])} "
           f"| {fmt(prod['mean_codex_best'])} | {disc['quality_runs']} | {fmt(disc['pass_rate'], True)} "
           f"| {hp} | {hd} | {hq} |\n")
    with open(hist, "a") as f:
        f.write(row)
    print(f"[eval-stats] snapshot appended to EVAL-HISTORY.md")
    print(f"  production: {prod['quality_runs']} quality runs, pass {fmt(prod['pass_rate'], True)}, "
          f"editor μ {fmt(prod['mean_editor'])}, codex-best μ {fmt(prod['mean_codex_best'])}, "
          f"runner-fails {prod['runner_fails']}")
    print(f"  discovery:  {disc['quality_runs']} quality runs, pass {fmt(disc['pass_rate'], True)}, "
          f"runner-fails {disc['runner_fails']}")
    print(f"  prompt hashes: PROD {hp} · DISC {hd} · QB {hq}")


if __name__ == "__main__":
    main()
