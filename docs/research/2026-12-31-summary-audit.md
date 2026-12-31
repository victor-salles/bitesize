# Title-aware standfirst evaluation

Tracking: [#121](https://github.com/victor-salles/bitesize/issues/121).

## Question

Does the description add useful information to the headline rather than retell it?
The cover uses only its first sentence, so novelty must appear immediately.

Reported reading examples in the 31 December 2026 edition include the Lula cabinet
appointments headline and the bus crash headline in Turkey. These are reader
observations, subsequently confirmed in the original delivered EPUBs. The exact source
materials were audited privately; the aggregate results are recorded below.

## Audit and controlled comparison

1. Read two or three recent editions (31 December and the nearest previous
   editions). Extract each title, original summary and source link from the actual
   EPUB or the edition's recorded data. Count each story only once; distinguish a
   missing summary from a repetitive one. For long articles, the standfirst may
   appear on the section opener while the article page displays key points.
2. Mark each pair: **repeats** (no substantive fact beyond title), **mixed**
   (repeats before adding a detail), **complements** (starts with useful detail),
   or **no summary**. Record concrete examples and the denominator per edition.
   Word overlap can help select candidates; it cannot establish semantic novelty.
3. Choose a fixed small sample of 6–8 articles, including reported examples,
   good existing summaries, a detail-rich source and a weak/RSS-only source if
   available. Keep the original title and source text, the same model, locale,
   truncation, and batch inputs. A refreshed article is not interchangeable with
   its original body; mark changed/missing sources and exclude them from a
   controlled before/after comparison if the original text is not recoverable.
4. Compare the baseline against each candidate using the existing model/provider
   only with authorization and remaining quota. Run one batch per candidate,
   not an entire edition for each. No extra paid API provider, bulk cache refresh,
   scheduling changes or multi-user regeneration. Keep prompts and responses
   separately from production caches until a winner is selected.

### Candidate A — direct editorial instruction

The shared rule in `gemini.SUMMARY_RULE` treats the title as already read.
Lead with the highest-value new fact grounded in the attached article body or RSS
excerpt. Permit one sentence, up to two, and return empty if no additional fact
is supported. Do not restate or paraphrase the title, speculate, add filler,
or invent any detail.

### Candidate B — explicit fact-difference check

Use Candidate A unchanged, plus:

> Before writing, silently identify the factual claims already conveyed by the
> headline. Identify concrete facts supported by the supplied article text but
> not conveyed by the headline; choose the one that best helps the reader
> understand the story, then optionally a second genuinely distinct fact. Check
> each final sentence against both the headline and the source. Delete any
> sentence that only rephrases a headline claim, or that cannot be directly
> supported by the supplied text. Output only the requested JSON, not your
> intermediate lists or analysis.

Neither candidate should forbid repeating necessary entities or words: repeating a
name to explain a new fact may be essential. Both must preserve the existing JSON
response contract, skip/relevance/tags behavior and output language.

### Scoring (per article, same input)

| Measure | Criterion |
| --- | --- |
| Opening value | 0 repeats headline; 1 vague/mixed; 2 clear concrete new fact |
| Overall novelty | 0 no new fact; 1 useful detail after repetition; 2 every sentence adds information |
| Verified facts | Count specific extra facts checked against the supplied source |
| Unsupported claims | Count factual claims not grounded in supplied text; any unsupported claim is a hard reject |
| Thin-source behavior | No made-up details or padded second sentence; empty is allowed when necessary |
| Readability | 0 unclear/ungrammatical; 1 acceptable; 2 concise and readable next to the title |

Record for each article: exact headline, baseline description, both candidate
descriptions, the source passage supporting each additional fact, score,
and one-sentence rationale. Prefer a candidate with no unsupported claims and
better opening value/novelty on the fixed sample; if tied, prefer the shorter
prompt. This is a lightweight qualitative evaluation, not statistical proof.

## Retest the edition

Preserve original story selection, order, source attribution, tags, publication date
and delivery target while replacing only summaries that were verified against the
frozen source. If original inputs are missing, do not claim a faithful rebuild.
Preview the generated EPUB locally; check cover headline/dek, contents, section
descriptions and individual article pages, plus counts and navigation. Do not
overwrite the archived original. Send a revised copy only to the explicitly
authorized reader and verify provider acceptance independently of Kindle receipt.

The unit tests exercise the actual pipeline with a mocked writing model; they
establish the prompt wiring, exact headline guard, cache freshness and rendered
output, not a real-model quality improvement. The controlled real-data comparison was completed below; the post-deployment reading check
remains a separate acceptance step.

## Follow-up from the controlled pilot

The delivered editions were checked privately. On the same eight frozen examples, both revised prompts led with a meaningful new fact on five of seven articles with source text (old-prompt rerun: zero of seven) and omitted the bodyless control. The sample was deliberately diagnostic, not a prevalence estimate or production quality guarantee. The longer procedural variant did not improve the count.

The 450-character input preview can stop mid-name/date or be dominated by a photo caption and navigation before the first substantive paragraph. Add an explicit guard against guessing truncated facts and treating unrelated captions as source facts. Consider a separate, paragraph-aware summary preview cap rather than changing the shared truncation setting or issuing extra requests. The one-off longer-context revision also produced headlining echoes and required editorial review; it does not isolate the effect of the longer preview or justify a production cap change by itself. Compare the same inputs with cleaner and longer previews in a separate bounded test, monitoring request cost, locale, novelty, and factual accuracy.

The reviewed one-off revised edition retained 168 identical article titles, bodies, links and ordering; 96 standfirsts were updated, 2 unsupported/duplicative source-less fillers removed, 50 unchanged and 20 originally absent. ZIP, XML, links, and article identity were verified; the revised copy was accepted by the existing delivery provider for the original reader only, without touching the original record. Device synchronization is unconfirmed. This personal correction used editorial review, not the production prompt alone.
