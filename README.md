# ClaimCheckID — Indonesian public-claim verification on GenLayer

Viral claims spread through Indonesian WhatsApp groups and Threads faster
than fact-checkers can answer them. ClaimCheckID is an Intelligent Contract
that verifies one public claim against one locked source excerpt, with
AI-validator consensus, and records a strict verdict any feed, label, or
moderation queue can act on.

## How it works

1. **Lock claim + source once** — `lock_claim(claim, source)` stores the
   claim (Bahasa Indonesia or English) and the source excerpt immutably.
   Neither can be edited afterwards, so the goalposts cannot move.
2. **AI validators check** — `check()` runs the non-comparative Equivalence
   Principle: the leader LLM judges the claim only against the locked
   source, validators check the verdict against the same grounding rule.
3. **Strict verdict enum** — output is normalized deterministically to
   `supported`, `contradicted`, or `unverifiable`.

The contract never holds funds. It is a pure verification oracle: verdict
in, label out. What a platform does with the label is the integrator's job.

## Why GenLayer

"Does this source actually support this claim?" is a reading-comprehension
judgment, not a hash comparison. GenLayer's Optimistic Democracy lets
validators reach consensus over that judgment trustlessly, in the claim's
own language, without trusting a single fact-checker's API key.

## Safety properties

- Claim and source are locked before checking; no post-hoc editing.
- Empty claim/source are rejected, so nothing is vacuously supported.
- Thin, vague, or off-topic sources yield `unverifiable`, never `supported`.
- Grounding is source-only: outside knowledge cannot rescue a claim.
- Verdict normalization is deterministic and unit-tested
  (`tests/test_normalize_verdict.py`, 10 cases).
- One check per deployment: no re-rolling until the answer changes.

## Deployment

- Network: GenLayer Studionet (chain 61999)
- Contract: `0xE1a7d2a7668bC017EBcf29ac10f6F14eD9999ae0`
- Deploy tx: `0x5faba66d5602712bd4a09a90e06c9b7dee83685b468b84f9f8af76086a35e479`
- Verified: consensus ACCEPTED; `get_state()` read back successfully (empty claim, unlocked, unchecked).

## Files

- `contracts/claim_check_id.py` — the Intelligent Contract
- `tests/test_normalize_verdict.py` — deterministic verdict-normalization tests

## Roadmap

- Multi-source claims with per-source verdicts
- Source URL fetching inside the checking step
- Claim registry with duplicate detection across deployments
- Bahasa Indonesia regional-language claim support
