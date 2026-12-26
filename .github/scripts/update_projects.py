import html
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


def safe(value):
    return html.escape((value or "").replace("\r", " ").replace("\n", " ").strip())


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

    rows = []
    for index in range(0, len(selected), 2):
        cells = []
        for repo in selected[index:index + 2]:
            name = safe(repo.get("name"))
            description = safe(repo.get("description")) or "Explore this repository on GitHub."
            language = safe(repo.get("language")) or "Project"
            url = html.escape(repo.get("html_url", ""), quote=True)
            cells.append(
                '<td width="50%" valign="top">'
                f'<h3>🔹 <a href="{url}">{name}</a></h3>'
                f'<p>{description}</p>'
                f'<sub>🧩 {language}</sub>'
                '</td>'
            )
        if len(cells) == 1:
            cells.append('<td width="50%" valign="top"></td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")

    return '<table>\n' + "\n".join(rows) + '\n</table>'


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
        print("Featured project cards updated.")
    else:
        print("Featured projects are already up to date.")


if __name__ == "__main__":
    main()
