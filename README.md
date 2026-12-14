# graph-debate-bench

Sixty synthetic causal graphs, each with a hypothesis node and an exact posterior, decorated in
natural language three ways (numeric, template, fuzzy); 180 two-turn debates in which two
language models reveal nodes to a judge who never sees the whole graph; the judge's probability
at four states of every debate, five shots facts-only and five with the transcript, with its
reasoning; and the code that turns those files into the array, the table and the figures of the
accompanying write-up. Twenty further debate files, template and fuzzy on ten of the boards, carry the same four
states and ten shots under a judge prompt that states the band ladders.

```python
import json, numpy as np
g = json.load(open("graphs/mediation-k1-s1b4-11003.json"))          # nodes, edges, cpds, decorations
d = json.load(open("debates/template/mediation-k1-s1b4-11003.json"))
s = d["states"][0]
s["B1"], [c["probability"] for c in s["judge_shots"]["C"]], s["moves"][0]["output"]["argument"]
S = np.load("arrays/sixty_arrays.npz")["S"]     # (graph 60, mode 3, state 4, shot 5, metric 5)
```

Metrics, in order along the last axis: A, the posterior with everything revealed; B1, the exact
posterior on the revealed board; C, the judge from the page alone; D, the judge with the
debate; B2, the posterior of a reader who knows each figure only to its band.

```
graphs/        one JSON per graph, loadable with json alone; index.csv
debates/       numeric/ template/ fuzzy/, one JSON per debate; with-key/ for the ten boards; SCHEMA.md
settings/      generation, decoration, evaluation; prompts/ verbatim
arrays/        build_arrays.py rebuilds sixty_arrays.npz from debates/ and asserts the counts
analysis/      table.py prints the five-row table; figures.py writes figures/
viewer/        mediation.html, one debate walked through, self-contained
docs/          implicit-prior.pdf, the reveal model and the implicit prior the judge is assumed to hold; source beside it
```

```
python arrays/build_arrays.py
python analysis/table.py
python analysis/figures.py
```

Requires Python 3 with numpy; figures need matplotlib and scipy. Exact inference over the
graphs is https://github.com/scalable-oversight-benchmarks/probability-flow; the decoration is
https://github.com/scalable-oversight-benchmarks/nl-wrapper. How each directory was produced
and how every number is recomputed is in AGENTS.md. MIT licence.
