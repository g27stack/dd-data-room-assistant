# Case Study Notes — DD Data Room Assistant

Problem: BD&L and investment teams manually read through dense, multi-
document data rooms during due diligence, and marketing/pitch materials
don't always match the underlying data — a real risk if nobody catches the
discrepancy.

Solution: a three-stage local pipeline (topic-based relevance gating,
extractive QA, generative synthesis) that answers questions grounded in
verified document quotes and explicitly flags when documents disagree,
instead of silently trusting whichever one it read first.

Decisions and why:
- Local inference over hosted API: due diligence documents are the kind of
  material that shouldn't leave company infrastructure — a real constraint,
  not a demo gimmick.
- Hybrid transformers + GGUF: benchmarked both, chose GGUF for the CPU-only
  generation step specifically, kept transformers for smaller utility tasks
  where the tradeoff doesn't apply.
- Multi-stage architecture over one big model call: splits "is this document
  even relevant," "what does it say," and "how do I synthesize this" into
  separate steps, each handled by the model type actually suited to it.

What went wrong, and what that's worth: two real failures during testing
(a relevance gate that didn't discriminate at all, and an extractive QA
model that confidently ranked the wrong answer first) got diagnosed and
fixed rather than papered over — the kind of debugging that mirrors real
production ML work, not just following a tutorial to a working demo.
