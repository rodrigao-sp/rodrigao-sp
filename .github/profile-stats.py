"""Build the public profile statistics card from GitHub's REST API."""

import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape


def get_json(url):
    request = Request(url, headers={"Accept": "application/vnd.github+json"})
    with urlopen(request, timeout=20) as response:
        return json.load(response), response.headers.get("Link", "")


api = f"{os.getenv('GITHUB_API_URL', 'https://api.github.com')}/users/{os.environ['GITHUB_REPOSITORY_OWNER']}"
profile, _ = get_json(api)
repositories = []
url = f"{api}/repos?type=owner&per_page=100"
while url:
    page, links = get_json(url)
    repositories.extend(page)
    url = next(
        (link.split(">")[0][1:] for link in links.split(", ") if 'rel="next"' in link),
        "",
    )

metrics = {
    "Repositórios públicos": len(repositories),
    "Estrelas recebidas": sum(repo["stargazers_count"] for repo in repositories),
    "Forks recebidos": sum(repo["forks_count"] for repo in repositories),
    "Seguidores": profile["followers"],
}
title = escape(f"Estatísticas de {profile['login']}")
rows = "\n".join(
    f'<text x="24" y="{68 + index * 26}">{label}</text>'
    f'<text x="326" y="{68 + index * 26}" text-anchor="end">{value}</text>'
    for index, (label, value) in enumerate(metrics.items())
)
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="350" height="175" viewBox="0 0 350 175" role="img" aria-labelledby="title">
  <title id="title">{title}</title>
  <rect width="350" height="175" rx="5" fill="#0d1117"/>
  <text x="24" y="35" fill="#00bfbf" font-family="sans-serif" font-size="18" font-weight="600">{title}</text>
  <g fill="#c9d1d9" font-family="sans-serif" font-size="14">
    {rows}
  </g>
</svg>
"""
output = Path("dist/github-stats.svg")
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(svg, encoding="utf-8")
