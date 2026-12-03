"""Render a private, offline report. Usage: python3 render.py INPUT.json NEW.html"""
import json
import os
import sys
from html import escape
from pathlib import Path


def render(data):
    names = ["Health", "Wealth", "Love", "Over Time"]
    gates = [data[k] for k in ("baseline_confirmed", "completed_guide_approved")]
    if not all(type(v) is bool for v in gates):
        raise ValueError("Both gates must be true or false.")
    if all(gates):
        names.append("Life Projection")
    if set(data["views"]) != set(names):
        raise ValueError("Views do not match the confirmation and guide gates.")
    title = escape(data["title"])
    nav, sections = [], []
    for n, name in enumerate(names):
        nav.append(f'<a href="#view-{n}">{name}</a>')
        cards = []
        for item in data["views"][name]:
            if not all(isinstance(item[k], str) and item[k].strip() for k in ("heading", "text")):
                raise ValueError("Each card needs a heading and text.")
            detail = escape(item.get("details", ""))
            detail = f"<details><summary>Evidence and assumptions</summary><p>{detail}</p></details>" if detail else ""
            cards.append(f'<article><h3>{escape(item["heading"])}</h3><p>{escape(item["text"])}</p>{detail}</article>')
        if not cards:
            raise ValueError("Empty view: " + name)
        sections.append(f'<section id="view-{n}"><h2>{name}</h2><div>{"".join(cards)}</div></section>')
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{title}</title><style>
*{{box-sizing:border-box}}body{{margin:auto;max-width:68rem;padding:clamp(1rem,4vw,3rem);background:#f5f4ee;color:#20342d;font:1.05rem/1.5 system-ui}}header{{padding:2rem;border-radius:1rem;background:#183a32;color:white}}h1,h2{{font-family:Georgia,serif;line-height:1.15}}nav{{display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0}}nav a{{padding:.55rem .9rem;color:#18412e;background:white;border-radius:1rem}}a[aria-current]{{background:#18412e;color:white}}section div{{display:grid;gap:.8rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,20rem),1fr))}}article{{border:1px solid #ccd5ca;padding:1rem;background:white;border-radius:.8rem;overflow-wrap:anywhere}}article:first-child{{grid-column:1/-1}}h3{{margin:0}}p{{white-space:pre-line}}summary{{cursor:pointer;color:#465a50}}@media print{{section[hidden]{{display:block}}nav{{display:none}}article{{break-inside:avoid}}}}
</style><main><header>PRIVATE LIFE PLANNING<h1>{title}</h1></header><nav aria-label="Report views">{"".join(nav)}</nav>{"".join(sections)}</main>
<script>function show(){{const links=[...document.querySelectorAll("nav a")];const active=links.find(a=>a.hash===location.hash)||links[0];for(const a of links){{document.getElementById(a.hash.slice(1)).hidden=a!==active;if(a===active)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current")}}}}addEventListener("hashchange",show);show()</script></html>'''


if __name__ == "__main__":
    html = render(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    fd = os.open(sys.argv[2], os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write(html)
