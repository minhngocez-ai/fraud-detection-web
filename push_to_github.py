import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://api.github.com"
EXCLUDE_DIRS = {".git", ".venv", "venv", "__pycache__"}
EXCLUDE_FILES = {"Thumbs.db", ".DS_Store"}


def request_json(url, method="GET", headers=None, data=None):
    headers = headers or {}
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request) as response:
            body = response.read().decode("utf-8")
            return json.loads(body)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8")
        raise RuntimeError(f"GitHub API error {exc.code}: {body}") from exc


def get_repo(owner, repo, token):
    url = f"{API_BASE}/repos/{owner}/{repo}"
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github+json"}
    return request_json(url, headers=headers)


def create_repo(repo, private, token):
    url = f"{API_BASE}/user/repos"
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github+json"}
    body = json.dumps({"name": repo, "private": private}).encode("utf-8")
    return request_json(url, method="POST", headers={**headers, "Content-Type": "application/json"}, data=body)


def get_authenticated_user(token):
    url = f"{API_BASE}/user"
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github+json"}
    return request_json(url, headers=headers)


def get_file_sha(owner, repo, path, token):
    url = f"{API_BASE}/repos/{owner}/{repo}/contents/{urllib.parse.quote(path, safe='')}"
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github+json"}
    try:
        result = request_json(url, headers=headers)
        return result.get("sha")
    except RuntimeError:
        return None


def create_or_update_file(owner, repo, path, content_bytes, message, token, sha=None):
    url = f"{API_BASE}/repos/{owner}/{repo}/contents/{urllib.parse.quote(path, safe='')}"
    payload = {
        "message": message,
        "content": base64.b64encode(content_bytes).decode("utf-8"),
    }
    if sha:
        payload["sha"] = sha
    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
    }
    return request_json(url, method="PUT", headers=headers, data=data)


def gather_files(root):
    file_list = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root)
        if rel_dir == ".":
            rel_dir = ""
        if any(part in EXCLUDE_DIRS for part in rel_dir.split(os.sep)):
            continue
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for filename in filenames:
            if filename in EXCLUDE_FILES:
                continue
            file_path = os.path.join(dirpath, filename)
            rel_path = os.path.join(rel_dir, filename) if rel_dir else filename
            file_list.append(rel_path.replace(os.sep, "/"))
    return sorted(file_list)


def main():
    parser = argparse.ArgumentParser(description="Upload current folder to GitHub using the REST API.")
    parser.add_argument("--owner", required=True, help="GitHub owner or username")
    parser.add_argument("--repo", required=True, help="GitHub repository name")
    parser.add_argument("--branch", default="main", help="Target branch name")
    parser.add_argument("--token-env", default="GITHUB_TOKEN", help="Environment variable containing GitHub token")
    parser.add_argument("--private", action="store_true", help="Create repo as private")
    parser.add_argument("--message", default="Upload project files", help="Commit message")
    args = parser.parse_args()

    token = os.environ.get(args.token_env)
    if not token:
        print(f"Error: environment variable {args.token_env} is not set.")
        sys.exit(1)

    try:
        repo_info = get_repo(args.owner, args.repo, token)
        print(f"Repository {args.owner}/{args.repo} exists.")
    except RuntimeError as exc:
        if "404" in str(exc):
            auth_user = get_authenticated_user(token)["login"]
            if auth_user != args.owner:
                print(
                    f"Repository does not exist and authenticated user is {auth_user}."
                    f" Cannot create repo under owner {args.owner} without organization permissions."
                )
                sys.exit(1)
            repo_info = create_repo(args.repo, args.private, token)
            print(f"Created repository {args.owner}/{args.repo}.")
        else:
            raise

    files = gather_files(os.getcwd())
    print(f"Found {len(files)} files to upload.")

    for path in files:
        with open(path, "rb") as f:
            content = f.read()
        sha = get_file_sha(args.owner, args.repo, path, token)
        action = "Updating" if sha else "Creating"
        print(f"{action} {path}...")
        create_or_update_file(args.owner, args.repo, path, content, args.message, token, sha=sha)

    print("Upload complete.")


if __name__ == "__main__":
    main()
