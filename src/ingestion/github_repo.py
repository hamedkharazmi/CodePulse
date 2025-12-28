import requests
from git import Repo
from datetime import datetime, timedelta
import textwrap


GITHUB_API = "https://api.github.com"


def _github_headers(token=None):
    headers = {
        "Accept": "application/vnd.github+json"
    }
    if token:
        headers["Authorization"] = f"token {token}"
    return headers


def fetch_commits(owner, repo, days=30, token=None, per_page=100):
    """
    Fetch commit SHAs for the last N days.
    """
    since_date = datetime.utcnow() - timedelta(days=days)
    since_iso = since_date.isoformat() + "Z"

    url = f"{GITHUB_API}/repos/{owner}/{repo}/commits"
    headers = _github_headers(token)

    commits = []
    page = 1

    while True:
        params = {
            "since": since_iso,
            "per_page": per_page,
            "page": page
        }

        resp = requests.get(url, headers=headers, params=params)
        resp.raise_for_status()

        data = resp.json()
        if not data:
            break

        commits.extend(data)
        page += 1

    return commits


def fetch_commit_detail(owner, repo, sha, token=None):
    """
    Fetch full commit detail (files, patches, stats).
    """
    url = f"{GITHUB_API}/repos/{owner}/{repo}/commits/{sha}"
    headers = _github_headers(token)

    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()


def commit_to_document(commit_detail, repo_name, diff_limit=800):
    """
    Convert a GitHub commit into:
    - embedded text (semantic)
    - metadata (filtering / logic)
    """

    commit = commit_detail["commit"]
    message = commit["message"]
    author = commit["author"]["name"]
    date = commit["author"]["date"]

    files = commit_detail.get("files", [])

    file_names = []
    patches = []

    for f in files:
        file_names.append(f["filename"])
        if "patch" in f:
            patches.append(f["patch"])

    diff_text = "\n".join(patches)
    diff_text = diff_text[:diff_limit]  # truncate for safety

    embedded_text = textwrap.dedent(f"""
        Commit message:
        {message}

        Files changed:
        {", ".join(file_names)}

        Diff summary:
        {diff_text}
    """).strip()

    return {
        "text": embedded_text,  # embed this
        "metadata": {           # do NOT embed this
            "repo": repo_name,
            "author": author,
            "date": date,
            "sha": commit_detail["sha"],
            "files_changed": file_names,
            "additions": commit_detail["stats"]["additions"],
            "deletions": commit_detail["stats"]["deletions"],
            "total_changes": commit_detail["stats"]["total"],
        }
    }


def ingest_repository(owner, repo, days=30, token=None):
    """
    Full ingestion pipeline:
    GitHub → commit docs → RAG-ready documents
    """

    commits = fetch_commits(
        owner=owner,
        repo=repo,
        days=days,
        token=token
    )

    documents = []

    for c in commits:
        sha = c["sha"]
        detail = fetch_commit_detail(owner, repo, sha, token)
        doc = commit_to_document(detail, repo)
        documents.append(doc)

    return documents


def ingest_local_repo(path, diff_limit=800):
    repo = Repo(path)
    documents = []

    for commit in repo.iter_commits():
        author = commit.author.name
        date = commit.committed_datetime.isoformat()
        message = commit.message.strip()
        sha = commit.hexsha

        files_changed = list(commit.stats.files.keys())
        diff_text = commit.diff(commit.parents[0] if commit.parents else None, create_patch=True)
        diff_text_str = "\n".join([d.diff.decode(errors="ignore") for d in diff_text if d.diff])
        diff_text_str = diff_text_str[:diff_limit]  # truncate

        embedded_text = textwrap.dedent(f"""
            Commit message:
            {message}

            Files changed:
            {', '.join(files_changed)}

            Diff summary:
            {diff_text_str}
        """).strip()

        documents.append({
            "text": embedded_text,
            "metadata": {
                "repo": path,
                "author": author,
                "date": date,
                "sha": sha,
                "files_changed": files_changed
            }
        })

    return documents



if __name__ == "__main__":
    OWNER = "hamedkharazmi"
    REPO = "Impact-Scope"
    GITHUB_TOKEN = None  # or os.getenv("GITHUB_TOKEN")

    docs = ingest_repository(
        owner=OWNER,
        repo=REPO,
        days=14,
        token=GITHUB_TOKEN
    )

    print(f"Ingested {len(docs)} commit documents")
    print(docs[0])

    # docs = ingest_local_repo("C:\\Users\\Hamed\\Desktop\\smart-test-analyzer\\impactscope")
    # print(f"Ingested {len(docs)} commit documents")
    # print(docs[0])
