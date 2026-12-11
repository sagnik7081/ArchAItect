"""
Batch evaluation of the ArchAItect agent pipeline (uses the LangGraph harness).

Runs the pipeline on 10 different project descriptions and reports:
  * how many runs completed with valid output in all 7 nodes
  * median / mean / min / max total time per run
  * per-node median latency and failure count
  * (optional) average overall score before vs after the improve step

Place this file in backend/ next to langgraph_pipeline_test.py, then run from backend/:

    python run_pipeline_batch.py                 # 10 prompts
    python run_pipeline_batch.py --pause 15      # wait 15 s between runs (Groq rate limits)
    python run_pipeline_batch.py --rescore       # also re-score the improved architecture
    python run_pipeline_batch.py --limit 3       # quick test with only 3 prompts

Writes batch_results.csv with one row per run.
"""
import argparse
import csv
import statistics
import time

from langgraph_pipeline_test import build_graph, NODE_KEYS
from app.agents.architecture_scorer_agent import score_architecture

PROMPTS = [
    "An online food-delivery platform for 100k daily users with real-time order tracking, payments and restaurant dashboards.",
    "A real-time chat application with group chats, file sharing and read receipts for 500k users.",
    "A video-streaming service with recommendations, adaptive bitrate playback and a creator upload portal.",
    "A mobile banking system with fund transfers, fraud detection and strict regulatory auditing.",
    "An e-commerce marketplace with product search, cart, payments and seller inventory management.",
    "A ride-hailing app with live driver matching, surge pricing and trip history.",
    "A hospital management system with appointments, electronic health records and lab integrations.",
    "A university learning platform with live classes, assignments, grading and plagiarism checks.",
    "An IoT platform ingesting sensor data from 50,000 smart-home devices with dashboards and alerts.",
    "A ticket-booking system for concerts that must survive sudden traffic spikes at sale time.",
]

NODES = ["requirements", "architecture", "diagram", "score", "improve", "cost", "explain"]
SCORE_KEYS = ["scalability_score", "security_score", "cost_score", "reliability_score", "maintainability_score"]


def overall(score: dict):
    vals = [score.get(k) for k in SCORE_KEYS]
    if any(not isinstance(v, (int, float)) for v in vals):
        return None
    return sum(vals) / len(vals)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pause", type=float, default=10.0, help="seconds to wait between runs")
    ap.add_argument("--limit", type=int, default=len(PROMPTS), help="number of prompts to run")
    ap.add_argument("--rescore", action="store_true", help="score the improved architecture too")
    args = ap.parse_args()

    graph = build_graph()
    prompts = PROMPTS[: args.limit]
    rows = []

    for i, req in enumerate(prompts, 1):
        print(f"[{i}/{len(prompts)}] {req[:70]}...")
        t0 = time.perf_counter()
        final = graph.invoke({"requirements": req, "timings": {}, "valid": {}, "failed": None})
        total = time.perf_counter() - t0

        completed = not final.get("failed") and all(final["valid"].get(n) for n in NODES)
        before = overall(final.get("score", {})) if final["valid"].get("score") else None
        after = None
        if args.rescore and completed:
            try:
                after = overall(score_architecture(final["improved_architecture"]))
            except Exception:
                after = None

        error_text = ""
        if final.get("failed"):
            out = final.get(NODE_KEYS[final["failed"]])
            error_text = str(out.get("error", out) if isinstance(out, dict) else out)[:300]
            print(f"    error: {error_text}")

        rows.append({
            "run": i,
            "error": error_text,
            "completed_all_nodes": completed,
            "failed_node": final.get("failed") or "",
            "total_seconds": round(total, 2),
            "score_before": None if before is None else round(before, 2),
            "score_after": None if after is None else round(after, 2),
            **{f"t_{n}": round(final["timings"].get(n, 0.0), 2) for n in NODES},
        })
        print(f"    {'OK' if completed else 'FAILED at ' + str(final.get('failed'))}  {total:.1f}s")
        if i < len(prompts):
            time.sleep(args.pause)

    with open("batch_results.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    ok = [r for r in rows if r["completed_all_nodes"]]
    print("\n================ SUMMARY ================")
    print(f"Runs completed with valid output in all 7 nodes: {len(ok)}/{len(rows)}")
    if ok:
        times = [r["total_seconds"] for r in ok]
        print(f"Total time per completed run: median {statistics.median(times):.1f}s, "
              f"mean {statistics.mean(times):.1f}s, min {min(times):.1f}s, max {max(times):.1f}s")
    fails = {}
    for r in rows:
        if r["failed_node"]:
            fails[r["failed_node"]] = fails.get(r["failed_node"], 0) + 1
    print("Failures by node:", fails if fails else "none")

    print("\nPer-node median latency (s) over all runs that reached the node:")
    for n in NODES:
        ts = [r[f"t_{n}"] for r in rows if r[f"t_{n}"] > 0]
        if ts:
            print(f"  {n:<13}{statistics.median(ts):>7.2f}")

    pairs = [(r["score_before"], r["score_after"]) for r in rows
             if r["score_before"] is not None and r["score_after"] is not None]
    if pairs:
        b = statistics.mean(p[0] for p in pairs)
        a = statistics.mean(p[1] for p in pairs)
        print(f"\nAverage overall LLM-rated score before -> after improve: {b:.2f} -> {a:.2f} (n={len(pairs)})")
        print("(The scorer is an LLM, so this is the model rating its own improvement; say 'LLM-rated'.)")

    print("\nSaved batch_results.csv")


if __name__ == "__main__":
    main()