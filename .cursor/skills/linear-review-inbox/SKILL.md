---
name: linear-review-inbox
description: Fetch maintainer comments and description edits from the legacy Linear inbox when the user asks about a past decision or recent changes. Use the review digest to fetch updates.
---

# Linear review inbox

Run the digest when the user asks about an update in the legacy inbox. Treat the maintainer’s comments and description edits as the source for the requested decision.

```bash
source .venv/bin/activate
python scripts/linear-review-inbox.py
```

That is the only fetch path. Do not `get_issue` / `list_comments` in a loop to reconstruct this queue. Do not use Linear notifications or Delegate.

Set the Linear OAuth client credentials locally with `LINEAR_CLIENT_ID` and `LINEAR_CLIENT_SECRET`, or supply an existing token with `LINEAR_ACCESS_TOKEN`.

If the script cannot authenticate and you have an authorized Linear connection, use `list_issues` with a recent `updatedAt` and `list_comments` on the matching issues.

## How to read the digest

- Report the decision from the current description and new comments.
- A missing snapshot (first run) prints recent issues the maintainer touched. Later runs print only **new** comments and **changed** descriptions.
- Empty output means do not invent work from stale chat.

## After absorbing

1. Keep the maintainer’s issue assigned to them. If execution follows, use a child issue.
2. Leave a short Linear comment if you took an action. Move the ticket on (`Done` when the question is answered).
3. Then record that you saw this inbox:

```bash
python scripts/linear-review-inbox.py --mark-seen
```

The snapshot lives in gitignored `data/linear-review-inbox.json`. It is what stops the next run from treating the same comments as news.
