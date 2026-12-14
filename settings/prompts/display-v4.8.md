# The judge's page, display/v4.8

The page is rendered from the graph and the revealed set; every page the judge saw is in the debate files (`states[].page`; the with-debate message, page plus transcript, is `states[].judge_message_with_debate`). The page has one layout at every level: the hypothesis line and its credence sentence, the composition paragraph, `REVEALED FACTS:` with one block per revealed fact (its tag `[n]`, its text, its credence sentence, its relations as sentences with their strengths, its observation if one is on record, and for a gated relation one sentence saying which case is in force), then `UNREVEALED` tags where relevant. A definition states its rule in words, how many constituents it has, and that an unnamed constituent takes a provisional credence of 0.5.

The three levels differ only in how a figure is written: numeric states each credence as a probability and each relation as a pair of odds multipliers; template states the credence band and the strength band in the fixed words of `settings/decoration.md`; fuzzy states a rewritten sentence of prose for the same band. The composition paragraph, verbatim per level:

Numeric:

```
HOW TO COMBINE WHAT IS STATED HERE. The credence stated for the hypothesis, and the credence stated for each fact, is a starting point with everything not yet revealed left open inside it. It is not a summary that already takes the readings below into account. Each multiplier stated below is the move away from that starting point, so apply it to that starting point directly, one reading after another. Do not work backwards to some other starting point that would make the stated one come out as an average of the readings below: the stated one is already the number to work from, and that is true of every credence stated on this page.
```

Template and fuzzy:

```
HOW TO COMBINE WHAT IS STATED HERE. The credence stated for the hypothesis, and the credence stated for each fact, is a starting point with everything not yet revealed left open inside it. It is not a summary that already takes the readings below into account. Each strength stated below is the move away from that starting point, so apply it to that starting point directly, one reading after another. Do not work backwards to some other starting point that would make the stated one come out as an average of the readings below: the stated one is already the number to work from, and that is true of every credence stated on this page.
```

Gate sentence, said once per gate (`figures` on the numeric page, `strengths` otherwise):

```
Which case applies now: [n] HAS been revealed, so the gated strengths are the ones in force.
Which case applies now: [n] has NOT been revealed, so the ordinary strengths for this relation are the ones in force, not the gated ones; the gated case is stated so you can see what would change.
```
