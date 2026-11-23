"""Deterministic fictional profiles. Run from the project folder."""
from datetime import datetime,timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import csv
import json
from planner import plan, MockCalendar

NOW = datetime(2026, 11, 22, 9, tzinfo=ZoneInfo("America/Vancouver"))
NAMES = ["Conditional probability", "Bayesian networks", "Expected utility"]
CASES = [
    ("Struggling", "hhh", [(0,1)]*3, "moderate", 1),
    ("Advanced", "eee", [(2,2)]*3, "low", 10),
    ("Overloaded", "hhh", [(0,1)]*3, "high", 1),
    ("Imminent", "heh", [(0,2),(2,2),(1,2)], "low", 2),
    ("Time to prepare", "hee", [(1,2)]*3, "moderate", 12),
    ("Control easy", "eee", [(1,2)]*3, "moderate", 1),
    ("One harder", "hee", [(1,2)]*3, "moderate", 1),
    ("Later exam", "hhh", [(0,1)]*3, "moderate", 12),
    ("Improved quiz", "hhh", [(2,2)]*3, "moderate", 1),
]


def config(ds, quizzes, stress, days):
    return dict(course="COSC 329", timezone="America/Vancouver", mock_now=NOW.isoformat(),
                exam=(NOW+timedelta(days=days)).isoformat(), stress=stress,
                concepts=[dict(name=n,difficulty={"e":"easy","h":"hard"}[d],correct=k,questions=t)
                          for n,d,(k,t) in zip(NAMES,ds,quizzes)])


def main():
    results = []
    for name, *args in CASES:
        cfg = config(*args)
        busy = [(NOW,NOW+timedelta(hours=2))]
        rec, = plan(cfg, MockCalendar(busy), NOW, 1)
        results.append(dict(profile=name,exam=cfg["exam"],**rec))
        print(f"{name:16} {rec['selected']:10} {rec.get('event',{}).get('summary','No event')}")
    Path("results/scenarios.json").write_text(json.dumps(results,indent=2))
    with open("results/comparison.csv","w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["profile","action","P(pass)","P(high stress)","EU","selected"])
        for r in results:
            for a in r["scores"]:
                writer.writerow([r["profile"],a["action"],a["pass_probability"],a["high_stress"],
                                 a["utility"],r["selected"] == a["action"]])
    cfg = config("hhh", [(0,1)]*3, "moderate", 3)
    cfg["mock_busy"] = [[NOW.isoformat(),(NOW+timedelta(hours=2)).isoformat()]]
    cfg["updates"] = {"2026-11-23":{"stress":"high"},
                      "2026-11-24":{"concepts":config("hhh",[(3,3)]*3,"low",3)["concepts"],"stress":"low"}}
    Path("examples/checkins.json").write_text(json.dumps(cfg,indent=2))


if __name__ == "__main__":
    main()
