import base64
import json
import pathlib
import subprocess
import sys
import time
import urllib.error
import urllib.request

BASE = pathlib.Path(__file__).resolve().parent.parent
REPO_NAME = "sc-resilience-ai-review"
REPO_DESC = "Supply Chain Resilience + AI/Big Data Literature Review (50 Core Papers [S01-S50], Excel Matrix, 4-Col Synthesis, 3-Page Review & CiteSpace Maps)"

EXCLUDE_PARTS = {"tmp", "__pycache__"}
EXCLUDE_SUFFIXES = {".pyc"}
EXCLUDE_NAMES = {".DS_Store", "Thumbs.db"}


def run_gh(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(["gh"] + args, capture_output=True, text=True, encoding="utf-8")


class HttpStatusError(RuntimeError):
    def __init__(self, code: int, msg: str):
        super().__init__(msg)
        self.code = code


def api_request(method: str, url: str, token: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    backoffs = [1.5, 3.0, 5.0]
    for attempt in range(4):
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", f"Bearer {token}")
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            if e.code in (500, 502, 503, 504) and attempt < 3:
                time.sleep(backoffs[attempt])
                continue
            raise HttpStatusError(e.code, f"HTTP {e.code} on {method} {url}: {body}") from e
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 3:
                time.sleep(backoffs[attempt])
                continue
            raise RuntimeError(f"Network error on {method} {url}: {e}") from e
    raise RuntimeError(f"Exhausted retries for {method} {url}")


def collect_files() -> list[pathlib.Path]:
    files = []
    for p in sorted(BASE.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(BASE)
        if any(part in EXCLUDE_PARTS for part in rel.parts):
            continue
        if p.suffix in EXCLUDE_SUFFIXES or p.name in EXCLUDE_NAMES:
            continue
        files.append(p)
    return files


def main():
    tok_res = run_gh(["auth", "token"])
    token = tok_res.stdout.strip()
    if tok_res.returncode != 0 or not token:
        print("FAILED_TO_GET_TOKEN")
        sys.exit(2)

    user_info = api_request("GET", "https://api.github.com/user", token)
    owner = user_info["login"]
    print(f"Authenticated GitHub user: {owner}")

    # Check or create public repository with initial README
    try:
        repo_info = api_request("GET", f"https://api.github.com/repos/{owner}/{REPO_NAME}", token)
        print(f"Repository {owner}/{REPO_NAME} already exists; updating default branch.")
    except HttpStatusError as e:
        if e.code != 404:
            raise
        print(f"Creating public repository {owner}/{REPO_NAME} ...")
        repo_info = api_request(
            "POST",
            "https://api.github.com/user/repos",
            token,
            {
                "name": REPO_NAME,
                "description": REPO_DESC,
                "private": False,
                "auto_init": True,
            },
        )
        time.sleep(2.5)

    branch = repo_info.get("default_branch", "main")

    ref_info = None
    for _ in range(6):
        try:
            ref_info = api_request("GET", f"https://api.github.com/repos/{owner}/{REPO_NAME}/git/ref/heads/{branch}", token)
            break
        except HttpStatusError:
            time.sleep(1.5)
    if not ref_info:
        raise RuntimeError(f"Could not resolve refs/heads/{branch}")

    head_sha = ref_info["object"]["sha"]
    print(f"Target branch: {branch} (HEAD={head_sha[:8]})")

    files = collect_files()
    print(f"Uploading {len(files)} project files as Git blobs...")

    tree_entries = []
    for idx, fpath in enumerate(files, 1):
        rel_posix = fpath.relative_to(BASE).as_posix()
        raw_bytes = fpath.read_bytes()
        b64_content = base64.b64encode(raw_bytes).decode("ascii")
        blob = api_request(
            "POST",
            f"https://api.github.com/repos/{owner}/{REPO_NAME}/git/blobs",
            token,
            {"content": b64_content, "encoding": "base64"},
        )
        tree_entries.append({
            "path": rel_posix,
            "mode": "100644",
            "type": "blob",
            "sha": blob["sha"],
        })
        print(f"  [{idx:02d}/{len(files)}] {rel_posix} ({len(raw_bytes):,} bytes)")

    new_tree = api_request(
        "POST",
        f"https://api.github.com/repos/{owner}/{REPO_NAME}/git/trees",
        token,
        {"tree": tree_entries},
    )
    commit_msg = "feat: upload Supply Chain Resilience + AI/Big Data 50-paper review archive"
    new_commit = api_request(
        "POST",
        f"https://api.github.com/repos/{owner}/{REPO_NAME}/git/commits",
        token,
        {
            "message": commit_msg,
            "tree": new_tree["sha"],
            "parents": [head_sha],
        },
    )
    api_request(
        "PATCH",
        f"https://api.github.com/repos/{owner}/{REPO_NAME}/git/refs/heads/{branch}",
        token,
        {"sha": new_commit["sha"], "force": False},
    )

    remote_tree = api_request(
        "GET",
        f"https://api.github.com/repos/{owner}/{REPO_NAME}/git/trees/{branch}?recursive=1",
        token,
    )
    remote_blobs = [x["path"] for x in remote_tree.get("tree", []) if x.get("type") == "blob"]
    print(f"Verified remote blobs on {branch}: {len(remote_blobs)} / local {len(files)}")
    assert len(remote_blobs) == len(files), "Mismatch between local and remote file count!"
    print(f"UPLOAD_SUCCESS: https://github.com/{owner}/{REPO_NAME}")


if __name__ == "__main__":
    main()
