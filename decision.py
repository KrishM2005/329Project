"""One-step expected utility under the evidence for this day."""
from functools import lru_cache
from datetime import timedelta
import pyagrum as gum
from model import ACTIONS, HOURS, QUIZ, STRAIN, STRESS, WINDOW, make_network

network = lru_cache(maxsize=1)(make_network)


def evaluate(concepts, stress, time_left, *, stress_penalty=32):
    if time_left <= timedelta(0):
        raise ValueError("Exam must be in the future")
    if len(concepts) != 3 or stress not in STRESS:
        raise ValueError("Provide exactly three concepts and low, moderate or high stress")
    w = 2 if time_left <= timedelta(days=2) else int(time_left <= timedelta(days=7))
    evidence = {"Stress": stress, "Window": WINDOW[w]}
    for i, c in enumerate(concepts, 1):
        name, difficulty = c["name"], c["difficulty"]
        n, k = c["questions"], c["correct"]
        if not isinstance(name, str) or not name.strip() or difficulty not in ("easy", "hard"):
            raise ValueError("Each concept needs a name and easy or hard difficulty")
        if type(n) != int or type(k) != int or not 0 <= k <= n <= 100:
            raise ValueError("Quiz counts must satisfy 0 <= correct <= questions <= 100")
        evidence[f"D{i}"] = difficulty
        likelihood = [p**k*(1-p)**(n-k) for p in QUIZ]
        evidence[f"M{i}"] = [v/max(likelihood) for v in likelihood]
    engine = gum.VariableElimination(network())
    rows = []
    for a, action in enumerate(ACTIONS):
        engine.setEvidence({**evidence, "Action": action})
        engine.makeInference()
        p = float(engine.posterior("Pass")[1])
        q = STRAIN[STRESS.index(stress)][a]
        value = 100*p - stress_penalty*q - 1.5*HOURS[a]
        rows.append(dict(action=action, pass_probability=p, high_stress=q, utility=value))
    mastery = [float(engine.posterior(f"M{i}")[1]) for i in range(1, 4)]
    return WINDOW[w], mastery, rows
