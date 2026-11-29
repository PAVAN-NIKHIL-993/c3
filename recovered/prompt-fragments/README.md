# Prompt fragments — pasted request text

The one artifact that carries the user's own prompt wording rather than generated code: a CSV of pasted requests and follow-ups captured during earlier work. It is the only genuine 'chat' trace in the upload, and it is a paste, not a transcript.

## What's here

- Pasted prompt text preserved verbatim
- Cross-referenced from docs/recoverable-fragments.md

## Files

| File | Description | Source blob | Size | SHA-256 (16) |
|---|---|---|---|---|
| [`prompts/pasted-prompts.csv`](prompts/pasted-prompts.csv) | Pasted prompt text (CSV) | `file_00000000dfb871fab99ac17eed2f9519.dat` | 11.1 KB | `1ab972ed9d86bf09` |

## Caveats

- This is not a conversation export: there are no speaker roles, timestamps or assistant turns.

Every file above is byte-identical to the uploaded blob unless marked as redacted. Original blob hashes and the full inventory live in [`manifest/artifacts.json`](../../manifest/artifacts.json).
