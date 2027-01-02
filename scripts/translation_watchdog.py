#!/usr/bin/env python3
"""Decide whether the reserve must start the translation agent because the Cloudflare clock is silent.

Reads from standard input the latest runs of the agent, as returned by the GitHub API. The clock starts the agent when 55 minutes
have passed since the last run, so within about 70 minutes: a longer silence means that it has stopped."""
from __future__ import annotations
import json,sys
from datetime import datetime,timedelta,timezone

SILENCE=timedelta(minutes=120)


def decide(runs:list[dict],now:datetime)->tuple[bool,str]:
    if any(run["status"]!="completed" for run in runs): return False,"the agent is already running or waiting"
    if not runs: return True,"no run found"
    last=max(datetime.fromisoformat(run["created_at"].replace("Z","+00:00")) for run in runs)
    minutes=int((now-last).total_seconds()//60)
    if now-last<SILENCE: return False,f"last start {minutes} minutes ago: the clock is working"
    return True,f"last start {minutes} minutes ago: the clock is silent"


# Runs in a row stopped at the same point without publishing anything. A quota is waited for with runs that end well, and a
# difficult page does not count, because the other pages are published.
STALLED_RUNS=3


def stopped_at(jobs:list[dict])->str|None:
    """The step at which a run has stopped without publishing anything; None when it has worked."""
    steps=[step for job in jobs if job["name"]=="translate" for step in job.get("steps") or []]
    if any(step["name"]=="Refresh the site after a publication" and step["conclusion"]=="success" for step in steps): return None
    return next((step["name"] for step in steps if step["conclusion"] in ("failure","cancelled","timed_out")),None)


def stalled(runs:list[list[dict]])->str|None:
    """The step at which the latest runs, newest first, have all stopped; None when there is nothing to report."""
    points=[stopped_at(jobs) for jobs in runs[:STALLED_RUNS]]
    return points[0] if len(points)==STALLED_RUNS and points[0] and len(set(points))==1 else None


def main()->int:
    if sys.argv[1:]==["--stalled"]:
        print(f"stalled={stalled(json.load(sys.stdin)) or ''}"); return 0
    start,reason=decide(json.load(sys.stdin)["workflow_runs"],datetime.now(timezone.utc))
    print(f"start={str(start).lower()}"); print(reason,file=sys.stderr)
    return 0


if __name__=="__main__": raise SystemExit(main())
