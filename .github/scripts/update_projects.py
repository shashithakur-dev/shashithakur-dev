import html
import json
import os
import urllib.request

USERNAME = os.environ.get("GITHUB_USERNAME", "shashithakur-dev")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README_PATH = "README.md"
START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"

# Curated summaries are based on each repository's README or project configuration.
# Keep these descriptions specific; avoid replacing them with generic repository text.
PROJECT_DETAILS = {
    "mern-ecommerce": {
        "title": "MERN E-Commerce",
        "description": "A full-stack online store with customer authentication, product and category management, cart, checkout, order history, admin workflows, and Stripe payment integration.",
        "stack": "React · Redux Toolkit · Node.js · Express · MongoDB · Stripe",
        "icon": "🛒",
    },
    "grocera": {
        "title": "Grocera",
        "description": "A grocery commerce platform with a React storefront and admin panel, backed by an Express API for products, orders, shipping labels, and email workflows.",
        "stack": "React · Node.js · Express · MongoDB · Stripe · Cloudinary",
        "icon": "🛍️",
    },
    "codemedic-ai": {
        "title": "CodeMedic AI",
        "description": "An AI-powered developer workspace for code diagnostics, website and repository audits, screenshot-to-code generation, API inspection, analysis history, and reports.",
        "stack": "Next.js · React · TypeScript · Supabase · Groq AI · Tailwind",
        "icon": "🤖",
    },
    "spaces": {
        "title": "46Spaces",
        "description": "A website and CMS platform with project and blog management, enquiry inbox, visual menu and form builders, media library, SEO settings, and a secure admin workspace.",
        "stack": "React · Vite · Express · Prisma · PostgreSQL",
        "icon": "🏢",
    },
    "tandil-app": {
        "title": "Tandil",
        "description": "An agriculture service management platform supporting role-based operations for clients, technicians, supervisors, HR, and area managers, including subscriptions, visits, orders, and reports.",
        "stack": "Laravel · PHP · MySQL · REST API",
        "icon": "🌾",
    },
    "nexus-ai": {
        "title": "Nexus AI",
        "description": "An enterprise-oriented agentic SaaS application foundation, combining a modern Next.js interface with backend services, data persistence, motion, and analytics visualisation.",
        "stack": "Next.js · React · Express · MongoDB · Framer Motion · Recharts",
        "icon": "🧠",
    },
    "Ascii-Pixel": {
        "title": "Ascii-Pixel",
        "description": "A creative Python project that transforms video frames into colourful ASCII animations while preserving original RGB colours, with adjustable resolution and smooth rendering.",
        "stack": "Python · OpenCV · NumPy · Pygame",
        "icon": "🎨",
    },
    "dakshini-sweets": {
        "title": "Dakshini Homemade Delights",
        "description": "A product-focused storefront for homemade ghee, biscuits, and cakes, with a responsive layout, product browsing, and brand storytelling.",
        "stack": "HTML · CSS · JavaScript",
        "icon": "🍰",
    },
    "shopify-ai-gateway": {
        "title": "Shopify AI Gateway",
        "description": "A lightweight serverless integration layer that securely bridges Shopify storefront workflows with the OpenAI API.",
        "stack": "Node.js · OpenAI API · Serverless",
        "icon": "🔌",
    },
    "contracts": {
        "title": "Smart Contract Workspace",
        "description": "A Hardhat-based Solidity development workspace configured with multiple compiler versions, OpenZeppelin contracts, and Ethereum tooling.",
        "stack": "Solidity · Hardhat · Ethers.js · OpenZeppelin",
        "icon": "🧩",
    },
    "taskflow": {
        "title": "Taskflow",
        "description": "A lightweight React and TypeScript starter project configured with Vite, Tailwind CSS, and Lucide icons for building modern workflow interfaces.",
        "stack": "React · TypeScript · Vite · Tailwind CSS",
        "icon": "⚡",
    },
    "portfolio": {
        "title": "Developer Portfolio",
        "description": "My personal portfolio repository for presenting development work, capabilities, and a direct way to connect about opportunities and projects.",
        "stack": "Portfolio · Web Development",
        "icon": "🌐",
    },
}

PROJECT_ORDER = [
    "mern-ecommerce", "grocera", "codemedic-ai", "spaces",
    "tandil-app", "nexus-ai", "Ascii-Pixel", "dakshini-sweets",
    "shopify-ai-gateway", "contracts", "taskflow", "portfolio",
]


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
    eligible = {
        repo["name"]: repo
        for repo in repositories
        if not repo.get("private")
        and not repo.get("fork")
        and not repo.get("archived")
        and repo.get("name") != USERNAME
    }

    ordered_names = [name for name in PROJECT_ORDER if name in eligible]
    # Include any future public repositories after the curated projects.
    ordered_names.extend(
        name for name in sorted(eligible, key=lambda n: eligible[n].get("updated_at", ""), reverse=True)
        if name not in PROJECT_DETAILS and name not in ordered_names
    )

    rows = []
    for index in range(0, len(ordered_names), 2):
        cells = []
        for name in ordered_names[index:index + 2]:
            repo = eligible[name]
            details = PROJECT_DETAILS.get(name, {})
            title = safe(details.get("title") or name.replace("-", " ").replace("_", " ").title())
            description = safe(details.get("description") or repo.get("description") or "Project details are available in the repository.")
            stack = safe(details.get("stack") or repo.get("language") or "Open source project")
            icon = details.get("icon", "💻")
            url = html.escape(repo.get("html_url", f"https://github.com/{USERNAME}/{name}"), quote=True)
            cells.append(
                '<td width="50%" valign="top">'
                f'<h3>{icon} <a href="{url}">{title}</a></h3>'
                f'<p>{description}</p>'
                f'<sub><b>{stack}</b></sub>'
                '</td>'
            )
        if len(cells) == 1:
            cells.append('<td width="50%" valign="top"></td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")

    if not rows:
        return "_No public projects found yet._"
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
        print("All public project cards updated.")
    else:
        print("Featured projects are already up to date.")


if __name__ == "__main__":
    main()
