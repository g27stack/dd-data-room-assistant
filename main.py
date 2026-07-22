from documents import load_documents
from generate_answer import NO_RESULTS_MESSAGE, generate_answer
from qa_extractor import extract_answers


def main():
    documents = load_documents()
    print(
        "Due Diligence Assistant — ask a question about the Vantage Lending "
        "data room, or type 'exit' to quit."
    )

    while True:
        question = input("\n> ").strip()
        if question.lower() in ("exit", "quit"):
            break
        if not question:
            continue

        try:
            all_results = extract_answers(question, documents)
            extracted_results = [
                {"filename": r["filename"], "candidates": r["candidates"]}
                for r in all_results
                if r["passed_gate"]
            ]

            if not extracted_results:
                print(NO_RESULTS_MESSAGE)
                continue

            print(generate_answer(question, extracted_results))
        except Exception as e:
            print(f"Something went wrong processing that question: {e}")


if __name__ == "__main__":
    main()
