# Due Diligence Data Room Assistant

A local-inference chatbot that answers natural language questions over a set
of confidential deal documents, grounding every answer in verified quotes
rather than free-form recall. Inspired by the BCG GenAI Forage job simulation
(Q&A over financial filings), adapted here into due diligence over a
fictional fintech company's data room.

This is the local-inference half of a two-part project. A companion version
will swap the generation step for a hosted API (OpenAI), reusing the same
architecture, to demonstrate both approaches.

## Why local inference

Due diligence documents — financials, cap tables, patents, term sheets — are
exactly the kind of material a company doesn't want leaving its own
infrastructure. Running inference entirely on local hardware is the
defensible choice here, not a cost-saving shortcut: nothing in the pipeline
ever sends document content to a third party.

## Architecture

Three stages, each a separate Hugging Face pipeline type, chained together:

1. **Relevance gate** (zero-shot classification, `facebook/bart-large-mnli`)
   — classifies the question into one of five fixed topics (credit risk,
   financials, IP, deal terms, regulatory), then checks each document's
   independent score for that specific topic (`multi_label=True`). Only
   documents that clear the threshold move to the next stage.
2. **Extractive QA** (`distilbert-base-cased-distilled-squad`) — pulls the
   top 5 candidate quoted spans, with confidence scores, from each surviving
   document.
3. **Generative synthesis** (Qwen2.5-3B-Instruct, GGUF, via
   `llama-cpp-python`) — writes the final answer using the candidate quotes
   as grounding, citing sources, and calling out disagreements between
   documents rather than silently picking one.

A conditional summarization pre-pass (`distilbart-cnn-12-6`) exists for
documents long enough to strain the model's context budget — a no-op on this
project's short mock documents, but present for a data room with longer
filings.

## Model choices, and why a hybrid

The generation step runs on Qwen2.5-3B-Instruct in GGUF format via
`llama-cpp-python` rather than plain `transformers`/PyTorch: the target
machine (2020 Intel MacBook Pro) has no GPU or Apple Silicon acceleration,
and PyTorch dropped Intel Mac wheels after around version 2.2.2 — running a
3B parameter model through unaccelerated, unquantized PyTorch on that
hardware isn't practical. GGUF's built-in quantization and llama.cpp's
CPU-optimized inference make it usable: ~10 tokens/sec, ~3.5GB resident
memory, 33s cold load / 3s warm.

`transformers` is still used directly, though — for the relevance gate,
extraction, and summarization pre-pass, all much smaller models where the
CPU-speed problem doesn't apply (`distilbart-cnn-12-6`: 22s load, ~1.9GB
RAM). Getting this hybrid working also surfaced real dependency conflicts
worth documenting: `torch` had to stay pinned at 2.2.2 for this hardware,
which forced `transformers` down to 4.46.3 (newer releases hard-require
`torch>=2.4`) and `numpy` below 2.0 (2.2.2 was built against the older NumPy
ABI). The venv also needed rebuilding on Python 3.11, since system Python
3.14 was newer than anything torch 2.2.2 supports.

## Engineering decisions worth knowing about

Two real failures surfaced during testing, both instructive:

**The relevance gate's first design failed outright.** Embedding the full
question into the candidate labels ("relevant to the question: ..." /
"not relevant to the question: ...") gave every document a near-uniform
0.88-0.98 "relevant" score — no discrimination at all. Zero-shot
classification is built on NLI models scoring short, plain-phrase
hypotheses; a full embedded question (especially negated) is out of
distribution for what these models were trained to judge. The fix: classify
against a fixed taxonomy of plain topic labels instead, with `multi_label=True`
so a document that genuinely spans multiple topics isn't forced into
picking just one.

**Extractive QA's top-ranked answer isn't always the right one.** Asked
about a Series C valuation, the pipeline confidently answered with a closing
date instead of the actual dollar figure — the correct answer was a
lower-ranked candidate the small SQuAD model simply didn't rank first. Fix:
return the top 5 candidates per document instead of just the top 1, and let
the larger generative model use its own judgment among them rather than
trusting extractive QA's ranking blindly — extraction narrows candidates
from raw text, generation judges semantic fit, playing to each model's
actual strength.

One further prompt tweak (loosening skepticism only when the top candidate
"didn't match the expected answer type") was tried and made a different case
worse — it caused the model to dismiss a correct-but-imprecisely-worded
figure and silently drop a real discrepancy. Reverted to the prior version,
which handles both known test cases correctly. Worth remembering: prompt
tuning is a search where fixing one failure mode can introduce another —
the discipline is picking the best confirmed version, not chasing a
theoretical perfect one.

## Limitations and the Stage 2 upgrade path

This is deliberately a "Stage 1" build: the six mock documents are small
enough to be classified and searched directly, with no real retrieval. The
relevance gate operates at a whole-document topic level, not at the level of
"does this document contain this specific fact" — which is why a document
can correctly pass the topic gate yet still not contain the exact answer.
The natural fix, once the embeddings coursework is done, is swapping the
topic-classification + extractive-QA approach for real semantic retrieval:
embedding-based chunk search would find the specific relevant passage
directly, rather than relying on a small model's document-level topic score
or its span-ranking heuristics.

## Running it

    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python main.py

Requires Python 3.11 (see dependency notes above for why). Ask a question
about the mock company in the data room, or type `exit` to quit.
