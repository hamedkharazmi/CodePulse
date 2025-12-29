# 🤖🧠 AI Commit Analysis Assistant

CodePulse is an AI-powered assistant designed to help developers, reviewers, and teams quickly understand the impact of code changes in a repository. Built as a project for the AI Agents Crash Course, it combines commit search, AI reasoning, and interactive tools to provide insights into your codebase.

![Demo](./images/demo.gif)

---

## 🚀 Overview

Understanding code changes in a large repository can be time-consuming. This assistant:

- Searches commit history in a repository
- Retrieves the most relevant commits for a given query
- Generates explanations for **what changed**, **why it changed**, and **impact analysis**

**Why it's useful:**

- Quickly answers developer questions about commits
- Provides direct references to commits and files
- Works via CLI or interactive web interface

**Vision & Roadmap (Planned to implement)** 

Modern development workflows often involve complex commits that touch multiple files, features, or modules. Understanding why changes happened, what was affected, and the potential risks is time-consuming. CodePulse aims to automate and enhance this process by offering:

- Commit Impact Analysis: Explain why a change happened and summarize its impact.
- Change Risk Intelligence: Highlight commits that may introduce breaking changes or require extra attention.
- File-aware & Logical Chunking: Automatically handle long or multi-file commits using smart chunking.
- Context-aware Responses: Understand not just the commit message but also the associated code changes and files.
- Flexible Interfaces: CLI, Streamlit UI, and potential future integrations (Slack, VSCode, etc.).
- Logging & Evaluation: Track all interactions, evaluate agent performance, and iteratively improve accuracy.

---

## ⚡ Installation

**Requirements:**

- Python 3.9+
- `uv`

```bash
pip install uv

git clone https://github.com/yourusername/CodePulse.git
cd CodePulse

uv sync
```

Set your OpenAI API key:

```bash
export OPENAI_API_KEY="your-key"
```

---

## 🖥️ Usage

### CLI Mode

```bash
uv run main.py
```

- Opens an interactive CLI
- Ask the agent questions about your repository
- Type `stop` to exit

### Web UI Mode

```bash
uv run streamlit run app.py
```

- Launches a Streamlit app
- Chat with the assistant in your browser
- Available at [http://localhost:8501](http://localhost:8501)

---

## ✨ Features

- 🔎 Search over Git commits
- 🤖 AI-generated explanations using **Pydantic AI + OpenAI (gpt-4o-mini)**
- 📂 Direct references to commit SHA and affected files
- 🖥️ Two interfaces: CLI (`main.py`) and Streamlit (`app.py`)
- 📝 Automatic logging of conversations into JSON files (`src/logs/`)

---

## 📚 Example Interaction

**Question:**  
> What is the impact of the recent roadmap changes?  

**Answer:**  
> The recent roadmap changes introduced updates to documentation, improved analysis guidance, and clarified limitations in Phase 1 of the static impact analysis. Commit references and affected files are provided to help developers understand the scope of changes.

---

## 🗂️ Project Structure

- **main.py** – CLI entry point  
- **app.py** – Streamlit web interface  
- **src/ingestion/** – Code for loading and chunking commits  
- **src/search/** – Commit search engine  
- **src/agent/** – AI agent setup and prompts  
- **src/logs/** – Logs interactions as JSON files  

---

## 📝 Logging

- Logs interactions with timestamps, model info, tools used, and conversation messages.
- Stored in `src/logs/` for auditing and analysis.

---

## 🧪 Tests

```bash
uv run pytest
```

- Minimal test coverage currently; contributions welcome

---

## ☁️ Deployment

To deploy on Streamlit Cloud:

1. Export dependencies:

```bash
uv export > requirements.txt
```

2. Push to GitHub  
3. Configure Streamlit Cloud to use `app.py` and set `OPENAI_API_KEY`  
4. Streamlit Cloud redeploys automatically on new commits
