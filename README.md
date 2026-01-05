# CodePulse

**An AI onboarding assistant that explains how and why a codebase evolved.**

CodePulse treats a repository’s git history as a *knowledge base*, not just a log of changes. It answers questions about **intent, impact, and evolution** of a codebase — the things that are usually lost between commits.

![Demo](./images/demo.gif)

---

## Why CodePulse exists

Modern repositories contain thousands of commits, but very little institutional memory.

* Commits show *what* changed — not *why*
* Documentation drifts or disappears
* Engineers leave, context goes with them
* New contributors struggle to understand past decisions

CodePulse bridges this gap by reasoning over **code evolution over time**, not just the latest snapshot of the code.

---

## What problem does it solve?

CodePulse is designed primarily for **engineer onboarding and debugging**.

It helps answer questions like:

* *Why was this part of the system refactored?*
* *What changes could have introduced this bug?*
* *How has this feature evolved over time?*
* *Which areas of the codebase change most frequently?*

Unlike code assistants that explain files or functions, CodePulse focuses on **historical reasoning**.

---

## How it works (high level)

CodePulse uses an agent-style pipeline:

1. **Question classification** – identify intent (why, regression, evolution, ownership)
2. **Time & scope detection** – infer relevant time ranges or versions
3. **Commit retrieval** – search commit history
4. **Relevance ranking** – score commits based on files, recency, and change patterns
5. **Context compression** – summarize diffs and commit messages
6. **Impact analysis** – reason about effects on the system
7. **Evidence-backed answer** – responses include commit hashes and file references

This keeps answers grounded in real repository data.

---

## What CodePulse is NOT

* ❌ A replacement for GitHub Copilot
* ❌ A code completion tool
* ❌ A generic chatbot over source files

CodePulse complements these tools by answering **why things changed**, not just **what the code does**.

---

## Example

**Question:**

> Why was the authentication middleware refactored?

**Answer (simplified):**

> The middleware was refactored to support token-based auth and remove session coupling. This change was introduced across 3 commits, primarily affecting `auth.py` and `middleware.py`, and coincided with the API versioning update.

Each answer references the relevant commits and files.

---

## Project structure

```
CodePulse/
├── main.py              # CLI interface
├── app.py               # Streamlit UI
├── src/
│   ├── agent/           # Agent logic and prompts
│   ├── ingestion/       # Commit loading and preprocessing
│   ├── search/          # Commit search and ranking
│   ├── valuation/       # Valuation-related logic
│   └── logs/            # Interaction logs
```

---

## Installation

### Requirements

* Python 3.9+
* uv

```bash
pip install uv
git clone https://github.com/hamedkharazmi/CodePulse.git
cd CodePulse
uv sync
```

Set your OpenAI API key:

```bash
export OPENAI_API_KEY="your-key"
```

---

## Usage

### CLI Mode

```bash
uv run main.py
```

### Web UI (Streamlit)

```bash
uv run streamlit run app.py
```

---

## Design goals

* Grounded answers with commit-level evidence
* Clear reasoning over code evolution
* Minimal dependencies and simple architecture
* Practical focus on real developer workflows

---

## Future directions / notes for improvement

* Improve question classification (intent detection: why / regression / evolution / ownership)
* Enhance time & scope detection (since version, tag, or commit ranges)
* Token-aware context compression to handle long histories
* Separate impact analysis from explanation for stronger reasoning
* Regression-focused analysis for bug investigations
* GitHub / repository integration
* Team-level insights and metrics over commit history

---

## License

MIT
