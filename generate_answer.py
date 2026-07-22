from pathlib import Path

from llama_cpp import Llama

MODEL_PATH = Path(__file__).resolve().parent / "models" / "qwen2.5-3b-instruct-q4_k_m.gguf"

SYSTEM_PROMPT = (
    "You are a due diligence assistant answering questions about a company's deal "
    "documents. Answer using ONLY the quotes provided below - do not use outside "
    "knowledge or make assumptions beyond what is stated. For each part of your "
    "answer, cite which document(s) it came from by filename. If quotes from "
    "different documents disagree on the same fact, explicitly point out the "
    "discrepancy instead of picking one value and ignoring the other.\n\n"
    "For each document, you are given several ranked candidate quotes produced by "
    "an automated extraction model, along with each candidate's confidence score. "
    "These are extraction candidates, not verified answers - the model does not "
    "always rank the actually-correct answer first. Use your own judgment to "
    "identify which candidate (if any) specifically and correctly answers the "
    "question, rather than defaulting to whichever candidate is ranked #1. If none "
    "of a document's candidates actually answer the question, don't use that "
    "document's candidates in your answer."
)

NO_RESULTS_MESSAGE = "No relevant information found in the data room for this question."

llm = Llama(
    model_path=str(MODEL_PATH),
    n_ctx=2048,
    n_threads=4,
    verbose=False,
)


def generate_answer(question, extracted_results):
    if not extracted_results:
        return NO_RESULTS_MESSAGE

    context_blocks = []
    for r in extracted_results:
        candidate_lines = "\n".join(
            f'    {i}. "{c["answer"]}" (score: {c["score"]:.2f})'
            for i, c in enumerate(r["candidates"], start=1)
        )
        context_blocks.append(f'- [{r["filename"]}]:\n{candidate_lines}')
    context_block = "\n".join(context_blocks)

    user_prompt = (
        f"Question: {question}\n\n"
        f"Extracted quotes from data room documents:\n{context_block}\n\n"
        "Write a synthesized answer following the instructions above."
    )

    output = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=300,
    )
    return output["choices"][0]["message"]["content"]


if __name__ == "__main__":
    from documents import load_documents
    from qa_extractor import extract_answers

    documents = load_documents()

    questions = [
        "What's the proposed valuation in the Series C term sheet?",
        "What is Vantage's current default rate?",
    ]

    for question in questions:
        all_results = extract_answers(question, documents)
        extracted_results = [
            {"filename": r["filename"], "candidates": r["candidates"]}
            for r in all_results
            if r["passed_gate"]
        ]

        print(f"=== {question} ===")
        print("Passed relevance gate:", [r["filename"] for r in extracted_results])
        print()
        print(generate_answer(question, extracted_results))
        print()
