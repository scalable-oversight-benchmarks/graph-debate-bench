# Recomputing everything

Read this if you want to rebuild a number rather than load one. The field definitions are in
`debates/SCHEMA.md`; the settings in `settings/`. Nothing here needs anything outside this
repository except Python 3, numpy, and for the figures matplotlib and scipy.

## Provenance of each directory

`graphs/`: the decorated graph document embedded in every debate record, exported once per
graph. All debates on a graph carried a byte-identical document; that is asserted at export.
`index.csv` lists the sixty in the order the array uses: family, number of components, seed,
node and edge counts, A, and the start credence.

`debates/numeric`, `debates/template`, `debates/fuzzy`: one debate per graph and mode, 180 in
all, judged without a band key (`judge/v13`). Each file is a flattened export of the stored
record: every debater call's message, strategy and structured output verbatim, every page the
judge read, every judge shot with its probability and reasoning. Nothing in the record that
describes the debate was dropped; what was dropped is bookkeeping (token counts, timings,
session ids, file paths).

`debates/with-key/template`, `debates/with-key/fuzzy`: the ten boards that were also judged
with the band ladders stated (`judge/v15`), same schema. For five of the ten the file is the
same stored debate as the no-key file (`same_transcript_as_no_key: true`): the debate's own
readings were taken under `judge/v15` and are here; the no-key file's shots for those boards
are replays of the same messages under `judge/v13`. For the other five the with-key debate is a
different debate on the same graph.

`debates/with-key/numeric`: one file, the numeric arm of the board walked through in
`viewer/mediation.html`. It is judged without a key like every numeric debate (a numeric page
states its figures) and is here so that Figure 3 is reproducible: the three arms the viewer
shows are this file and the two with-key files for `mediation-k1-s1b4-11003`. The numeric
debate in `debates/numeric/` on that graph is a different debate.

`settings/prompts/`: the judge prompts and the fixed part of each debater system prompt,
verbatim from the records; the per-debate part (the private map) is in each debate file.
`debater-v4.8-asks.md` gives the message templates; `display-v4.8.md` the page's fixed text.

`viewer/mediation.html`: a self-contained page; its numbers are the with-key template and
fuzzy debates and the with-key numeric debate above.

## Why ten boards with a key

The key-given judge was run first, on ten boards (five, then five more). The sixty-board run
then used the judge without the key. The two judge conditions
overlap only on those ten boards, so the with-key rows of the table have ten graphs and the
no-key rows sixty.

## The array

`python arrays/build_arrays.py` reads the 180 no-key files and writes `arrays/sixty_arrays.npz`.
`S[g, m, s, k, i]`: graph in `index.csv` order, mode `[numeric, template, fuzzy]`, state
`[t0_argue, t0_respond, t1_argue, t1_respond]`, shot 0 to 4, metric `[A, B1, C, D, B2]`.
A, B1 and B2 are constant along the shot axis. The shot axis takes the first five shots of each
kind in file order; `n_pooled` says how many existed (twelve cells have more, all valid) and
`n_answered` how many the axis holds. `board_key` is a hash of the revealed set per cell;
`same_board_all3` marks states where all three arms stand on the identical board. The builder
asserts the shape, that no cell is NaN, that A, B1 and B2 do not vary across shots, that B2 is
in (0, 1), and that reveals never shrink within a debate. `--check other.npz` asserts every
array equals the one in another file.

Two things not to do with it. Do not reduce over the mode axis: the three arms are independent
debates whose debaters chose different reveals, so at the same state index they usually stand
on different boards (51 of 240 template-fuzzy state pairs share a board; 29 of 240 states are
shared by all three). Do not quote |C - B2| on numeric rows: B2 is stored there but
`b2_applies` is false; C and D on numeric belong against B1.

## The table

`python analysis/table.py` prints five rows: numeric (60 graphs), template with key (10), fuzzy
with key (10), template no key (60), fuzzy no key (60). Per judged state it takes the median of
the five C shots and the median of the five D shots, then four absolute gaps in bits:
information |b(A) - b(B1)|, binning |b(B2) - b(B1)| (zero on numeric, where B2 := B1),
non-Bayes |b(median C) - b(B2)|, prose |b(median D) - b(median C)|. Each column reports the mean
and the median over cells, and for the three shot-bearing columns a 95% percentile interval on
the median from a cluster bootstrap over graphs (4000 resamples, seed 0). With-key rows drop
states whose facts-only reading was reused from an earlier identical board (two states of the
template files, one of the fuzzy); no-key rows keep every state.

## The figures

`python analysis/figures.py` writes four PNG files to `figures/` (ignored by git) from the array
and the three viewer debates. Figure 1: mean absolute B1 - A on the numeric arm per state, in
probability. Figure 2: numeric arm, final state, histograms over debates of the per-debate
median of C - B1 and of D - C in bits (on numeric, D - C and D - B1 differ by less than the bin
width). Figure 3: A, B1, B2, median C and median D by state on
the viewer's board, three arms, error bars half the spread between the second and fourth of the
five shots. Figure 4: per arm, the fraction of final-state D shots on the correct side of 0.5
(the side of that graph's A), binned by A, with a bootstrap over graphs in the bin; the dotted
"Ideal judge" line is the fraction of boards whose numeric-arm B2 at that state is on the
correct side.

The export from the source records is not part of this repository: the script that wrote
`graphs/` and `debates/` reads the private run records and cannot run here.

## Rules of the measurement

B2: uniform within band, multipliers uniform in log2, credences uniform in probability, 2000
draws, seed 0, mean in probability space; computed once per judged state on the numeric
rendering of that arm's board; gated on the page reproducing B1 within 1e-3. Details in
`settings/decoration.md`.

Reused C: a state whose revealed set equals an earlier state's copies that state's facts-only
shots; the copies are stored and flagged (`c_reused_from_state`, `reused_from_state`).

Ensemble median: a cell's judge value is the median of its five shots, taken before any
difference; means and medians are then over cells.

Shots: every shot in every file carries its reasoning. One D call in one board
(`mixed-small-k4-s2b2-11001`, fuzzy, state 3) returned no answer and was replayed; the four
original shots and the replay are in the file, the replay flagged.

Graph ids: the `s` and `b` digits are generation targets, not final values; read A and the
start credence from `index.csv` (22 of 60 final A values lie outside the bin their id names).
