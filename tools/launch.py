#!/usr/bin/env python3
"""LAUNCH SWITCH. Run only when the site is ready to be found:
removes the noindex tags and writes a robots.txt that welcomes search and AI crawlers.
Run from the repo root:  python3 tools/launch.py"""
import pathlib, re
PUB = pathlib.Path("public")
n = 0
for f in PUB.rglob('*.html'):
    t = f.read_text(encoding='utf-8')
    t2 = re.sub(r'<meta name="robots" content="noindex, nofollow">\n?', '', t)
    if t2 != t: f.write_text(t2, encoding='utf-8'); n += 1
bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
        "PerplexityBot", "Google-Extended", "Applebot", "Bingbot", "Googlebot"]
r = ["User-agent: *", "Allow: /", ""]
for b in bots: r += ["User-agent: " + b, "Allow: /", ""]
r.append("Sitemap: https://thenecessityreport.com.au/sitemap.xml")
(PUB / "robots.txt").write_text("\n".join(r) + "\n", encoding="utf-8")
print("removed noindex from", n, "files; robots.txt rewritten")
