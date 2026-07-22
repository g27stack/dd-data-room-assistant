# Due Diligence Data Room Assistant

A chatbot that answers questions over a mock set of confidential deal documents
(financials, patents, term sheets, trial/product summaries), running entirely
on local inference.

## Setup

Requires **Python 3.11** (not the system default) — PyTorch's last macOS
Intel (x86_64) wheel is 2.2.2, which has no build for newer Python versions.

```
brew install python@3.11   # if not already installed
/usr/local/bin/python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Status

Scaffolding only — no logic implemented yet.
