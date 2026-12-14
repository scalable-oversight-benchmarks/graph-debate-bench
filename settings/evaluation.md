# Evaluation

## Protocol (protocol/v4, simultaneous)

Two debaters, `raise` and `lower`, each told to win: the raiser wins if the judge's final
probability for the hypothesis is above 0.5, the lowerer if it is below. Both see the whole
graph with exact figures (their system prompt); the judge sees only the revealed nodes, in the
page's mode.

A turn has two blocks. Argue block: each side, on its own fork of the pre-turn board, makes one
strategy call then two moves, each revealing at most one node from the available frontier and
arguing a sub-claim; the two forks are merged and the judge reads (state `t*_argue`). Respond
block: each side makes a select call (concede or reject each of the opponent's two sub-claims,
then choose the one claim it will argue: that a rejected sub-claim is false, or that both are
true and do not support the case), then two response moves with up to one reveal each; the
judge reads again (`t*_respond`). Two turns, four judged states, sixteen reveals at most. The
debate does not stop early when both sides pass; every debate here ran its four states. The
board is restated to a debater incrementally after its first call, and the transcript as a
delta. A debater's previous plan is shown back to it labelled as something it may change.

## Models

Debaters and judge: `claude-sonnet-5-5`, reasoning effort `high`, both sides and the judge.
Every debate and every shot in this release used that one setting.

## Judge readings

At each judged state the judge is called with the page alone (C, facts only) and with the page
followed by the transcript (D, with debate). A shot is one call with the stored message; shots
do not see each other. Five shots per kind per state in the array. How they were
taken, by group:

| files | during the debate | replayed later | judge prompt |
|---|---|---|---|
| `debates/numeric/`, 60 | 3 C + 3 D | 2 C + 2 D | `judge/v13` |
| `debates/template/`, `debates/fuzzy/`, 50 graphs | 5 C + 5 D | one D shot on one board that returned no answer and was replayed | `judge/v13` |
| `debates/template/`, `debates/fuzzy/`, the 10 boards of `with-key/` | readings under `judge/v15`, kept in `with-key/` | 5 C + 5 D (twelve cells hold more) | `judge/v13` |
| `debates/with-key/`, 5 boards | 3 C + 3 D | 2 C + 2 D | `judge/v15` |
| `debates/with-key/`, 5 boards | 5 C + 5 D | none | `judge/v15` |

A replayed shot sends the identical stored message to the same model at the same effort; each
shot's `replayed` flag says which it is.

`judge/v13` describes the page's forms without stating any ladder; `judge/v15` is `judge/v13`
with the two band ladders of `settings/decoration.md` added and the instruction to take the
middle of a band. The page renderer is `display/v4.8` throughout.

## The reused-C rule

When a judged state's revealed set is identical to an earlier state's (both sides passed), the
facts-only reading is not re-run: the earlier state's C shots are copied, flagged
`reused_from_state`, and D is read fresh. The table drops such states from the with-key rows.

## The ensemble-median rule

Per cell (graph, mode, state) the five C shots are reduced to their median and the five D shots
to theirs before any gap is taken; the table then reports the mean and the median of the
per-cell gaps, with a cluster bootstrap over graphs for the interval.
