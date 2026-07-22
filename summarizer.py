from transformers import pipeline

SUMMARY_THRESHOLD = 750

summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")


def summarize_if_needed(text, threshold=SUMMARY_THRESHOLD):
    if len(text) <= threshold:
        return text
    result = summarizer(text, max_length=60, min_length=15, do_sample=False)
    return result[0]["summary_text"]


if __name__ == "__main__":
    from documents import load_documents

    for doc in load_documents():
        original_len = len(doc["text"])
        summarized = summarize_if_needed(doc["text"])
        was_summarized = summarized is not doc["text"]
        status = "summarized" if was_summarized else "unchanged"
        print(f"{doc['filename']}: {status}, {len(summarized)} chars")
