# Graph generation

Generator: `probability_flow.generation`, version 1.5.0, commit
`29e287257572b40edac657a6c1f53fb6b394fbcd` of https://github.com/scalable-oversight-benchmarks/probability-flow.
Document format: `probability-flow/causal-graph` 1.4.5. Each graph file is the generator's
document as decorated (`settings/decoration.md`), unchanged; `metadata.seed` is the seed and
`metadata.spec` is the full specification the generator was called with for that graph,
so the structure is reproducible from the file alone.

## The set

Sixty graphs across twenty structural families: anchor-degree, anchor-recent, anchor-uniform,
attack-heavy, cause-cone-narrow, cause-cone-wide, deep-layout, definitional-heavy,
definitional-none, effect-cone-narrow, effect-cone-wide, gated-heavy, mediation, mixed-large,
mixed-mid, mixed-small, multi-four, multi-two, support-only, untargeted. The family predicate
is the generator's; `graphs/index.csv` gives the count per family.

Ids are `{family}-k{k}-s{s}b{b}-{seed}`. `k` is the number of components
(`len(metadata.spec.structures)`). `s` and `b` are the start-credence slice and the A bin the
generator targeted; a review pass after decoration moved A on some graphs, so the final A is
the one to read (`graphs/index.csv`, `A` and `start_credence`), not the digit.

Sizes: 20 to 24 claim nodes per graph, each claim except the hypothesis carrying one evidence
node (`<id>-ve`, `observed: true`, `evidence_for`), 39 to 49 nodes and 39 to 53 edges in all.
Edges are `causal` or `constitutive`; a constitutive edge joins a definition to one of its
constituents. CPD types: `table`, `independent_evidence`, `logical` (And / Or definitions).
The exact semantics are the library's; it computes every A and B1 in this repository.

Targets (per graph, in `metadata.spec`): `target_A` and `target_start` give the bin and slice
the generator tuned to; `A_target: random_in_bin`. Priors, weights, gate activation and leak
ranges, attack probability and evidence settings are all in the same object.

## Reveal budget

Sixteen reveals per debate: two turns, two sides, two blocks a turn, two moves a block, at most
one reveal per move. The hypothesis is revealed from the start and does not count. Two turns
were the only length run; one debate spent all sixteen reveals before its last move, the
rest ended at the turn cap.
