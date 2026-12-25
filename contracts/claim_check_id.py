# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *
import json

# ClaimCheckID v0.1.0: Indonesian public-claim verification oracle.
# A submitter locks a public claim (e.g. a viral WhatsApp/Threads statement in
# Bahasa Indonesia) together with a source excerpt. AI-validator consensus
# checks whether the source actually supports the claim and records a strict
# verdict other systems can act on (label, moderation queue, fact-check feed).
# The contract never holds funds and never edits the claim after locking.

MAX_CLAIM_CHARS = 1000
MAX_SOURCE_CHARS = 4000
VALID_VERDICTS = ("supported", "contradicted", "unverifiable")


def normalize_verdict(raw: str) -> str:
    """Map free-form LLM output to a strict verdict enum (deterministic)."""
    text = (raw or "").strip().lower()
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            text = str(parsed.get("verdict", "")).strip().lower()
    except Exception:
        pass
    for verdict in VALID_VERDICTS:
        if text == verdict:
            return verdict
    if "unverifiable" in text or "insufficient" in text or "cannot verify" in text:
        return "unverifiable"
    if "contradict" in text or "false" in text or "hoax" in text:
        return "contradicted"
    if "support" in text or "true" in text:
        return "supported"
    return "unverifiable"


class ClaimCheckID(gl.Contract):
    submitter: Address
    claim: str
    source: str
    locked: bool
    verdict: str
    checked: bool

    def __init__(self):
        self.submitter = gl.message.sender_address
        self.claim = ""
        self.source = ""
        self.locked = False
        self.verdict = ""
        self.checked = False

    @gl.public.write
    def lock_claim(self, claim: str, source: str) -> None:
        assert not self.locked, "claim already locked"
        assert 0 < len(claim) <= MAX_CLAIM_CHARS, "claim length"
        assert 0 < len(source) <= MAX_SOURCE_CHARS, "source length"
        self.submitter = gl.message.sender_address
        self.claim = claim
        self.source = source
        self.locked = True

    @gl.public.write
    def check(self) -> None:
        assert self.locked, "claim not locked yet"
        assert not self.checked, "already checked"
        claim = self.claim
        source = self.source

        def fn() -> str:
            return source

        raw = gl.eq_principle.prompt_non_comparative(
            fn,
            task=(
                "You verify an Indonesian public claim against the source excerpt "
                "provided as input. Judge ONLY from that source, never from outside "
                "knowledge. Answer with exactly one word: 'supported' if the source "
                "clearly and specifically supports every part of the claim, "
                "'contradicted' if the source clearly contradicts the claim, or "
                "'unverifiable' if the source is too thin, vague, off-topic, or "
                "missing to decide. A thin source must never yield 'supported'. "
                "CLAIM: " + claim
            ),
            criteria=(
                "The verdict must be grounded only in the provided source excerpt, "
                "require specific support for every part of the claim, and be "
                "exactly one of: supported, contradicted, unverifiable."
            ),
        )
        self.verdict = normalize_verdict(raw)
        self.checked = True

    @gl.public.view
    def get_state(self) -> dict:
        return {
            "submitter": str(self.submitter),
            "claim": self.claim,
            "source": self.source,
            "locked": self.locked,
            "verdict": self.verdict,
            "checked": self.checked,
        }
