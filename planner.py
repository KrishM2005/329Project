"""Run one exam plan, optionally applying dated quiz/stress check-ins."""
import argparse
from datetime import date, datetime, time, timedelta, timezone
import json
from zoneinfo import ZoneInfo
from calendar_api import MockCalendar, GoogleCalendar, event_id
from decision import evaluate
from model import ACTIONS, HOURS

BREAKS = {"intensive": "Five cycles of 50 minutes of practice and a 10-minute break.",
          "moderate": "Two cycles of 50 minutes of practice and a 10-minute break.",
          "light": "50 minutes of review and 10 minutes of recall."}


def instant(value, zone):
    dt = datetime.fromisoformat(value)
    if dt.utcoffset() is None:
        raise ValueError("Include a UTC offset in timestamps")
    return dt.astimezone(zone)


def slot(start, end, hours, busy):
    length = timedelta(hours=hours)
    cursor = start
    for left, right in sorted(busy):
        if right <= cursor:
            continue
        if cursor + length <= min(left, end):
            return cursor
        cursor = max(cursor, right)
    return cursor if cursor + length <= end else None


def plan(cfg, calendar, now, days, confirm=lambda event: True):
    zone = ZoneInfo(cfg["timezone"])
    if now.utcoffset() is None:
        raise ValueError("Planning clock requires a UTC offset")
    now = now.astimezone(zone)
    exam = instant(cfg["exam"], zone)
    if exam <= now or days < 1 or not cfg["course"].strip():
        raise ValueError("Provide a future exam, course title and positive planning horizon")
    concepts, stress = cfg["concepts"], cfg["stress"]
    updates = sorted((date.fromisoformat(k), v) for k,v in cfg.get("updates", {}).items())
    output = []
    for offset in range(min(days, (exam.date()-now.date()).days+1)):
        day = now.date() + timedelta(days=offset)
        while updates and updates[0][0] <= day:
            _, change = updates.pop(0)
            concepts = change.get("concepts", concepts)
            stress = change.get("stress", stress)
        start = max(now, datetime.combine(day, time(9), zone))
        end = min(exam, datetime.combine(day, time(20), zone))
        ref = now if offset == 0 else (start if start < exam else datetime.combine(day, time(), zone))
        if ref >= exam:
            break
        window, mastery, scores = evaluate(concepts, stress, exam.astimezone(timezone.utc)-ref.astimezone(timezone.utc))
        key = event_id(cfg["course"], exam, day)
        record = dict(day=str(day), stress=stress, window=window, concepts=concepts,
                      mastery=mastery, scores=scores)
        previous = calendar.existing(key)
        if previous:
            record.update(selected=None, status="already reserved", event=previous)
        else:
            busy = calendar.busy(start, end) if end > start else []
            slots = {a: slot(start, end, h, busy) for a,h in zip(ACTIONS[1:], HOURS[1:])}
            for r in scores:
                r["feasible"] = r["action"] == "rest" or slots[r["action"]] is not None
            chosen = max((r for r in scores if r["feasible"]), key=lambda r:r["utility"])
            action = chosen["action"]
            record.update(selected=action, status="rest" if any(slots.values()) else "no study slot")
            if action != "rest":
                begin = slots[action]
                finish = begin + timedelta(hours=HOURS[ACTIONS.index(action)])
                topics = [c["name"] for _,c in sorted(zip(mastery,concepts), key=lambda pair:pair[0])]
                event = dict(id=key, summary=f"{cfg['course']} | {action.title()} | {topics[0]}",
                             description=BREAKS[action]+" Work in this order: "+", ".join(topics))
                for field, value in (("start",begin),("end",finish)):
                    event[field] = dict(dateTime=value.isoformat(), timeZone=zone.key)
                if confirm(event):
                    if slot(begin, finish, HOURS[ACTIONS.index(action)], calendar.busy(begin, finish)) == begin:
                        record.update(status="scheduled", event=calendar.insert(event))
                    else:
                        record.update(status="conflict during booking")
                else:
                    record.update(status="declined")
        output.append(record)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config")
    parser.add_argument("--days", type=int, default=1)
    parser.add_argument("--google", action="store_true")
    args = parser.parse_args()
    cfg = json.load(open(args.config, encoding="utf8"))
    zone = ZoneInfo(cfg["timezone"])
    now = datetime.now(zone)
    if args.google:
        cal = GoogleCalendar.connect()
        def confirm(event):
            print(event["summary"], event["start"]["dateTime"], "to", event["end"]["dateTime"])
            return input("Create this event on your primary calendar? Type YES: ") == "YES"
    else:
        now = instant(cfg["mock_now"], zone) if "mock_now" in cfg else now
        busy = [(instant(l, zone),instant(r, zone)) for l,r in cfg.get("mock_busy", [])]
        if any(r <= l for l,r in busy):
            raise ValueError("Busy intervals must have positive duration")
        cal = MockCalendar(busy)
        confirm = lambda event: True
    print(json.dumps(plan(cfg, cal, now, args.days, confirm), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"Invalid configuration: {exc}")
