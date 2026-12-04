# Known issues

## Unused section-cover settings

Section openers are built directly from the stories. The pipeline still generates separate AI cover material for each section. The dashboard also shows `index_entries_per_page` and `top_picks_on_cover`, which the current EPUB layout does not use.

## AI backends can fail during a digest

Antigravity can exit early or time out on large batches. BiteSIze maps retired Gemini 3.5 Flash model IDs to their 3.8 Flash equivalents. If the backend fails, the digest can still build with fallback relevance scores and missing summaries.

Jev requests can fail if a key lacks model access or the provider rate-limits the run. The Jev tab groups failed requests under a single error banner. Check that the key has access to the model if runs keep failing.

## Some feeds and articles cannot be fetched

Individual feeds can reject requests. Preview shows a fetch error for those sources, and the digest continues with the remaining feeds. Archive mirrors sometimes recover articles with thin text, but coverage varies by publication.

## Relevance scores can cluster

The pipeline spreads length-based fallback scores and can rerank a batch when model scores cluster. Check how much spread these steps produce across a full digest.

## Dashboard reads are open to local processes

The dashboard binds to loopback. Write operations require a token, and other processes on the machine can read settings and sources. See [the local threat model](SECURITY.md).
