import json
import os
import urllib.request

USERNAME = os.environ.get("GITHUB_USERNAME", "shashithakur-dev")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README_PATH = "README.md"
START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"


def fetch_repositories():
    url = (
        f"https://api.github.com/users/{USERNAME}/repos"
        "?type=owner&sort=updated&direction=desc&per_page=100"
    )
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profile-readme-project-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def clean(value):
    return (value or "").replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def render_projects(repositories):
    selected = [
        repo for repo in repositories
        if not repo.get("private")
        and not repo.get("fork")
        and not repo.get("archived")
        and repo.get("name") != USERNAME
    ][:6]

    if not selected:
        return "_No public projects found yet._"

    lines = []
    for repo in selected:
        name = clean(repo.get("name"))
        description = clean(repo.get("description")) or "No description provided yet."
        language = clean(repo.get("language")) or "Project"
        url = repo.get("html_url", "")
        lines.append(
            f"- **[{name}]({url})** · {language}\n"
            f"  {description}"
        )
    return "\n\n".join(lines)


def main():
    with open(README_PATH, "r", encoding="utf-8") as file:
        readme = file.read()

    if START not in readme or END not in readme:
        raise RuntimeError("README project markers are missing.")

    projects = render_projects(fetch_repositories())
    before, remainder = readme.split(START, 1)
    _, after = remainder.split(END, 1)
    updated = f"{before}{START}\n{projects}\n{END}{after}"

    if updated != readme:
        with open(README_PATH, "w", encoding="utf-8") as file:
            file.write(updated)
        print("Featured projects updated.")
    else:
        print("Featured projects are already up to date.")


if __name__ == "__main__":
    main()
