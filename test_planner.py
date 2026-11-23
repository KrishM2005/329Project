from datetime import timedelta
from unittest.mock import MagicMock
import pytest
from calendar_api import GoogleCalendar
from decision import evaluate, network
from demo import CASES, NOW, config
from model import ACTIONS, HOURS
from planner import MockCalendar, plan, slot


def profile():
    return config(*CASES[0][1:])


def run(cfg=None, cal=None):
    return plan(cfg or profile(), cal or MockCalendar(), NOW, 1)[0]


def test_structure_and_cpts():
    net = network()
    assert net.size() == 10 and net.sizeArcs() == 9
    assert len(net.topologicalOrder()) == 10
    assert not net.check()
    for i in net.nodes():
        table = net.cpt(i)
        assert table.min() >= 0 and table.max() <= 1
        for total in table.toarray().sum(axis=-1).flatten():
            assert total == pytest.approx(1)


def test_hand_calculation():
    r = run()
    posterior = .32*.2/(.32*.2+.68*.8)
    assert r["mastery"] == pytest.approx([posterior]*3)
    baseline = .2+.74*posterior
    for row, gain, strain, hours in zip(r["scores"], [0,.27,.48,.73], [.10,.14,.28,.61], HOURS):
        p = baseline + (1-baseline)*gain*.88
        assert row["pass_probability"] == pytest.approx(p)
        assert row["utility"] == pytest.approx(100*p-32*strain-1.5*hours)


@pytest.mark.parametrize("case,expected",list(zip(CASES,["intensive","rest","light","moderate","light","light","moderate","light","light"])))
def test_decisions(case,expected):
    r = run(config(*case[1:]))
    assert r["selected"] == expected == max(r["scores"],key=lambda row:row["utility"])["action"]


def test_booking_conflict_retry_and_duration():
    cal = MockCalendar([(NOW,NOW+timedelta(hours=2))])
    r = run(cal=cal)
    assert r["event"]["start"]["dateTime"] == (NOW+timedelta(hours=2)).isoformat()
    assert r["event"]["end"]["dateTime"] == (NOW+timedelta(hours=7)).isoformat()
    assert run(cal=cal)["status"] == "already reserved"
    assert len(cal.events) == 1


@pytest.mark.parametrize("free,expected",[(0,"rest"),(1,"light"),(2,"moderate")])
def test_limited_calendar(free,expected):
    cal = MockCalendar([(NOW+timedelta(hours=free),NOW+timedelta(hours=11))])
    assert run(cal=cal)["selected"] == expected
    assert len(cal.events) == int(free>0)


@pytest.mark.parametrize("minutes",[-1,0,5])
def test_exam_boundary(minutes):
    cfg = profile()
    cfg["exam"] = (NOW+timedelta(minutes=minutes)).isoformat()
    if minutes<=0:
        with pytest.raises(ValueError):
            run(cfg)
    else:
        assert run(cfg)["status"] == "no study slot"


@pytest.mark.parametrize("field,value",[("correct",-1),("questions",None),("difficulty","extreme"),("name","")])
def test_invalid(field,value):
    cfg = profile()
    cfg["concepts"][0][field] = value
    with pytest.raises(ValueError):
        run(cfg)


def test_missing():
    cfg = profile()
    del cfg["exam"]
    with pytest.raises(KeyError):
        run(cfg)


def test_unassessed_and_strong_evidence():
    cfg = config("hee",[(0,0),(50,100),(100,100)],"low",4)
    assert run(cfg)["mastery"] == pytest.approx([.32,.72,1])


def test_decline():
    cal = MockCalendar()
    assert plan(profile(), cal,NOW,1,lambda _:False)[0]["status"] == "declined"
    assert not cal.events


def test_google_contract():
    pytest.importorskip("googleapiclient", reason="install requirements-google.txt for the SDK contract test")
    service = MagicMock()
    adapter = GoogleCalendar(service)
    response = service.freebusy.return_value.query.return_value.execute
    response.return_value = {"calendars":{"primary":{"busy":[{"start":NOW.isoformat(),"end":(NOW+timedelta(hours=1)).isoformat()}]}}}
    assert adapter.busy(NOW,NOW+timedelta(hours=2)) == [(NOW,NOW+timedelta(hours=1))]
    event = run()["event"]
    adapter.insert(event)
    service.events.return_value.insert.assert_called_once_with(calendarId="primary",body=event)
    response.return_value = {"calendars":{"primary":{"errors":[{"reason":"notFound"}]}}}
    with pytest.raises(RuntimeError):
        adapter.busy(NOW,NOW+timedelta(hours=1))


def test_updated_evidence():
    import json
    cfg = json.load(open("examples/checkins.json"))
    records = plan(cfg, MockCalendar(), NOW, 4)
    assert [r["selected"] for r in records] == ["moderate","light","light","rest"]
    assert records[-1]["status"] == "no study slot"


def test_new_conflict_aborts_insert():
    class Changed(MockCalendar):
        def busy(self, start, end):
            if end - start == timedelta(hours=5):
                return [(start,end)]
            return []
    cal = Changed()
    assert run(cal=cal)["status"] == "conflict during booking"
    assert not cal.events


def test_slot_search_between_unsorted_intervals():
    intervals = [(NOW+timedelta(hours=4),NOW+timedelta(hours=6)),
                 (NOW,NOW+timedelta(hours=2))]
    assert slot(NOW,NOW+timedelta(hours=7),2,intervals) == NOW+timedelta(hours=2)


def test_quiz_likelihood_rescaled():
    cfg = config("hee",[(100,100),(0,100),(50,100)],"low",4)
    posteriors = run(cfg)["mastery"]
    assert posteriors == pytest.approx([1,0,.72])


def test_exam_offset_conversion():
    cfg = profile()
    from datetime import timezone
    cfg["exam"] = (NOW+timedelta(days=1)).astimezone(timezone.utc).isoformat()
    assert run(cfg)["scores"] == run()["scores"]


@pytest.mark.parametrize("case", CASES, ids=[case[0] for case in CASES])
def test_exact_enumeration(case):
    """Independent joint sum over eight mastery states; no inference-engine calls."""
    from itertools import product
    from math import prod
    from model import EFFICIENCY, GAIN, STRAIN, STRESS, WINDOW
    cfg = config(*case[1:])
    result = run(cfg)
    masses = []
    for bits in product((0, 1), repeat=3):
        factors = []
        for bit, concept in zip(bits, cfg["concepts"]):
            prior = .72 if concept["difficulty"] == "easy" else .32
            p = .8 if bit else .2
            k, n = concept["correct"], concept["questions"]
            factors.append((prior if bit else 1-prior) * p**k * (1-p)**(n-k))
        masses.append((bits, prod(factors)))
    total = sum(mass for _, mass in masses)
    s = STRESS.index(cfg["stress"])
    w = WINDOW.index(result["window"])
    for i, score in enumerate(result["scores"]):
        predicted = 0
        for bits, mass in masses:
            baseline = .2 + .74*sum(bits)/3
            predicted += mass/total * (baseline + (1-baseline)*GAIN[i][w]*EFFICIENCY[s])
        assert score["pass_probability"] == pytest.approx(predicted)
        assert score["utility"] == pytest.approx(100*predicted - 32*STRAIN[s][i] - 1.5*HOURS[i])


def test_all_exported_cpts():
    import csv
    import json
    net = network()
    seen = set()
    with open("results/cpts.csv", newline="") as src:
        for row in csv.DictReader(src):
            node = row["node"]
            assignment = json.loads(row["parent assignment"])
            assert set(assignment) == {net.variable(i).name() for i in net.parents(node)}
            key = (node, tuple(sorted(assignment.items())), row["state"])
            assert key not in seen
            seen.add(key)
            assert net.cpt(node)[{**assignment, node: row["state"]}] == pytest.approx(float(row["probability"]))
    assert len(seen) == sum(net.cpt(i).domainSize() for i in net.nodes())


def test_stress_weight_sweep():
    from sensitivity import experiment
    rows = list(experiment())
    assert [r["action"] for r in rows if r["selected"]] == ["intensive","intensive","moderate","moderate"]
    for row in rows:
        base = next(r for r in rows if r["weight"] == 32 and r["action"] == row["action"])
        assert row["pass_probability"] == pytest.approx(base["pass_probability"])
        assert row["utility"] == pytest.approx(base["utility"] - (row["weight"]-32)*row["high_stress"])


@pytest.mark.parametrize("remaining,expected", [(48,"urgent"),(48.01,"soon"),(168,"soon"),(168.01,"far")])
def test_time_bands(remaining, expected):
    cfg = profile()
    assert evaluate(cfg["concepts"], cfg["stress"], timedelta(hours=remaining))[0] == expected


def test_midnight_exam_ends_previous_day():
    cfg = profile()
    cfg["exam"] = (NOW + timedelta(hours=15)).isoformat()
    assert len(plan(cfg, MockCalendar(), NOW, 2)) == 1


def test_google_retry_after_duplicate():
    pytest.importorskip("googleapiclient", reason="install requirements-google.txt for the SDK contract test")
    from googleapiclient.errors import HttpError
    from httplib2 import Response
    service = MagicMock()
    adapter = GoogleCalendar(service)
    event = run()["event"]
    get = service.events.return_value.get.return_value.execute
    get.side_effect = [HttpError(Response({"status": "404"}), b"{}"), event]
    assert adapter.existing(event["id"]) is None
    service.events.return_value.insert.return_value.execute.side_effect = HttpError(
        Response({"status": "409"}), b"{}")
    assert adapter.insert(event) == event
    assert get.call_count == 2
