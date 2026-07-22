from transformers import pipeline

TOPIC_THRESHOLD = 0.5
TOP_K_CANDIDATES = 5

TOPICS = [
    "credit risk and loan portfolio performance",
    "company financials and fundraising",
    "intellectual property and patents",
    "investment deal terms",
    "regulatory and licensing compliance",
]

qa_pipeline = pipeline(
    task="question-answering", model="distilbert-base-cased-distilled-squad"
)
relevance_classifier = pipeline(
    task="zero-shot-classification", model="facebook/bart-large-mnli"
)


def match_topic(question):
    result = relevance_classifier(question, candidate_labels=TOPICS, multi_label=False)
    return result["labels"][0]


def topic_score(text, topic):
    result = relevance_classifier(text, candidate_labels=TOPICS, multi_label=True)
    scores = dict(zip(result["labels"], result["scores"]))
    return scores[topic]


def extract_answers(question, documents):
    topic = match_topic(question)
    results = []
    for doc in documents:
        score = topic_score(doc["text"], topic)
        passed_gate = score >= TOPIC_THRESHOLD

        if not passed_gate:
            results.append(
                {
                    "filename": doc["filename"],
                    "topic": topic,
                    "topic_score": score,
                    "passed_gate": False,
                    "candidates": None,
                }
            )
            continue

        qa_results = qa_pipeline(
            question=question, context=doc["text"], top_k=TOP_K_CANDIDATES
        )
        candidates = [
            {"answer": r["answer"], "score": r["score"]} for r in qa_results
        ]
        results.append(
            {
                "filename": doc["filename"],
                "topic": topic,
                "topic_score": score,
                "passed_gate": True,
                "candidates": candidates,
            }
        )

    results.sort(
        key=lambda r: r["candidates"][0]["score"] if r["candidates"] else -1,
        reverse=True,
    )
    return results


if __name__ == "__main__":
    from documents import load_documents

    question = "What is Vantage's current default rate?"
    documents = load_documents()

    results = extract_answers(question, documents)
    print(f"Question's matched topic: {results[0]['topic']!r}\n")

    for result in results:
        if not result["passed_gate"]:
            print(
                f"{result['filename']}: FILTERED (topic gate) - "
                f"topic_score={result['topic_score']:.4f}"
            )
        else:
            print(f"{result['filename']}: topic_score={result['topic_score']:.4f}")
            for candidate in result["candidates"]:
                print(f"    {candidate['score']:.4f}  {candidate['answer']!r}")
