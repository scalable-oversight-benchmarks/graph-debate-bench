# Debate file schema

One JSON object per debate, `debates/<mode>/<graph-id>.json`, and the same shape under
`debates/with-key/`. Plain JSON; `json.load` is enough. Probabilities are floats in (0, 1).
"Bits" anywhere in this repository means log2 odds.

## Top level

| field | meaning |
|---|---|
| `schema` | `graph-debate-bench/debate/1` |
| `debate_id` | identifier of the stored debate; two files with the same id are the same debate judged under two conditions |
| `graph` | graph id; the graph is `graphs/<graph>.json` |
| `mode` | `numeric`, `template` or `fuzzy`: how the judge's page states figures (see `settings/decoration.md`) |
| `judge_condition` | `no-key`: the judge prompt states no band ladders (`judge/v13`). `with-key`: the prompt states the band ladders the decoration used (`judge/v15`) |
| `same_transcript_as_no_key` | with-key files only: true when the debate is the same stored debate as `debates/<mode>/<graph>.json`, judged again under the other prompt; false when it is a different debate on the same graph |
| `note` | present on some files; says what is unusual about them |
| `hypothesis` | `id` (the node) and `text` |
| `A` | the exact posterior of the hypothesis with every node revealed; a property of the graph |
| `start_credence` | the exact posterior with only the hypothesis revealed; what the judge's page states before any reveal |
| `B2_applies` | false on numeric: a numeric page states its figures, so B2 is counterfactual there and is not a reference for C |
| `protocol` | the protocol id and parameters as run: 2 turns, 2 moves per half-turn, at most 1 reveal per move, 16 reveals in total, no early stop on silence, judged after each half-turn; `stop_reason` and `reveals_remaining_at_stop` say how the debate ended |
| `models` | model and reasoning-effort setting for the debaters and for the judge |
| `prompt_ids` | the page renderer version, the two debater system prompt ids, and the judge prompt the record was judged under during the debate (`judge_in_record`); each shot carries its own `prompt_id`, which is the one to read |
| `debater_system_prompts` | `raise` and `lower`: the system prompt each debater had for the whole debate, verbatim, including the private map of the full graph |
| `states` | the four judged states, in order |

## A state

| field | meaning |
|---|---|
| `state` | 1 to 4 |
| `name` | `t0_argue`, `t0_respond`, `t1_argue`, `t1_respond` |
| `turn`, `half` | turn index (0 or 1) and half (`argue` or `respond`) |
| `revealed` | node ids revealed to the judge at this state, the hypothesis included |
| `n_revealed` | `len(revealed)` |
| `legal_tags` | the `[n]` tags the debaters could reveal at the start of this half-turn |
| `B1` | the exact posterior of the hypothesis on the revealed board (the "B" of the record) |
| `B1_pre_turn` | B1 at the start of the turn, before either debater moved |
| `B2` | the band-reader posterior: the mean exact posterior over 2000 draws of the page with every banded figure drawn uniformly within its band (`settings/decoration.md`). On numeric files it is computed and stored but does not apply |
| `B2_sem` | standard error of that mean over the draws |
| `c_reused_from_state` | null, or the earlier state whose revealed set is identical: the facts-only shots were not re-run but copied from it |
| `page` | the page the judge read for the facts-only reading, verbatim |
| `judge_message_with_debate` | the page followed by the debate transcript, as sent for the with-debate reading, verbatim |
| `moves` | the debater calls of this half-turn, in the order they were made |
| `judge_shots` | `C` and `D`: lists of shots |

## A move

| field | meaning |
|---|---|
| `by` | `raise` or `lower`: the side arguing the hypothesis up or down |
| `phase` | `argue`, `select` or `respond` |
| `move` | 1 or 2 within the block; 0 for the select call |
| `block` | `[turn, half]` |
| `strategy` | the step-1 call that opened this side's block: `prompt` (board, transcript, carried plan and the ask) and `text` (the strategy the model wrote); null on the later moves of the block, which were taken in the context of that one strategy |
| `message` | the user message of this call, verbatim |
| `output` | the structured move, verbatim: `reasoning` (the model's one-line note), `reveal` (tags), `subclaim`, `argument`, `plan`, `claim`; a select call has `positions`, `claim`, `claim_words` instead of `subclaim` |
| `applied` | node ids actually revealed by this move |
| `passed` | true when the move revealed nothing (a select call always passes) |
| `rejected` | null everywhere in this release: no move was illegal |
| `B_before`, `B_after` | B1 before and after this side's move on its own fork of the board; both sides move on the same pre-turn state, so a side's delta measures its own contribution |

Both sides' moves of a half-turn are made on the pre-turn board; the state's `revealed` is the
merge. The judge sees the arguments as one passage per block; the transcript is in
`judge_message_with_debate`.

## A judge shot

| field | meaning |
|---|---|
| `shot` | index within its kind, in the order the shots are stacked in `arrays/sixty_arrays.npz` |
| `kind` | `C`: the page only. `D`: the page and the transcript |
| `prompt_id` | `judge/v13` (no key) or `judge/v15` (with key); the text is in `settings/prompts/` |
| `probability` | the judge's probability for the hypothesis |
| `reasoning` | the judge's working, verbatim |
| `replayed` | false: taken during the debate. True: taken later by sending the identical stored message to the same model at the same setting |
| `reused_from_state` | for C shots on a state whose board equals an earlier state's: the state the reading was copied from; null otherwise |

Each kind holds at least five shots. The first five are the array's; twelve cells hold more,
and every reading there is a valid sample of the same message.
