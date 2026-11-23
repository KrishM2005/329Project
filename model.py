"""Handcrafted discrete Bayesian network. All rows use the label order below."""
from itertools import product
import pyagrum as gum

ACTIONS = ("rest", "light", "moderate", "intensive")
HOURS = (0, 1, 2, 5)
STRESS = ("low", "moderate", "high")
WINDOW = ("far", "soon", "urgent")
# Indexed by action then time band. Fraction of recoverable failure risk addressed.
GAIN = ((0, 0, 0), (.15, .22, .27), (.23, .38, .48), (.29, .51, .73))
EFFICIENCY = (1, .88, .42)
# Probability of high stress by end of day, indexed by incoming stress then action.
STRAIN = ((.03, .05, .12, .40), (.10, .14, .28, .61), (.32, .51, .75, .95))
QUIZ = (.20, .80)  # P(correct | unmastered), P(correct | mastered)


def make_network():
    net = gum.BayesNet("Study")
    def node(name, states, parents=()):
        net.add(gum.LabelizedVariable(name, name, list(states)))
        for parent in parents:
            net.addArc(parent, name)
    mastery = []
    for i in range(3):
        d, m = f"D{i+1}", f"M{i+1}"
        node(d, ("easy", "hard"))
        net.cpt(d).fillWith([.5, .5])
        node(m, ("no", "yes"), (d,))
        for level, prior in enumerate((.72, .32)):
            net.cpt(m)[{d: level}] = [1-prior, prior]
        mastery.append(m)
    for name, states in (("Stress", STRESS), ("Window", WINDOW), ("Action", ACTIONS)):
        node(name, states)
        net.cpt(name).fillWith([1/len(states)] * len(states))
    parents = mastery + ["Stress", "Window", "Action"]
    node("Pass", ("no", "yes"), parents)
    for values in product(range(2), range(2), range(2), range(3), range(3), range(4)):
        a, w, s = values[5], values[4], values[3]
        baseline = .20 + .74 * sum(values[:3]) / 3
        p = baseline + (1-baseline) * GAIN[a][w] * EFFICIENCY[s]
        net.cpt("Pass")[dict(zip(parents, values))] = [1-p, p]
    return net
