#!/usr/bin/env python3
"""Build a demo site from a JSON spec: python3 build.py spec.json  -> writes <slug>/index.html"""
import json, sys, html, urllib.parse, pathlib

def esc(s): return html.escape(str(s), quote=True)

def build(spec, out_root):
    s = spec
    t = s.get("theme", {})
    bg, panel, ink, muted, accent, accent2 = (t.get(k, d) for k, d in [
        ("bg", "#faf6ef"), ("panel", "#ffffff"), ("ink", "#1d1714"), ("muted", "#6d6158"),
        ("accent", "#b3261e"), ("accent2", "#e0a526")])
    head_font = t.get("font", "Bricolage Grotesque")
    font_q = urllib.parse.quote_plus(head_font) + ":wght@400;700;800"
    maps = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote_plus(s["address"])
    tel = "tel:" + "".join(c for c in s["phone"] if c.isdigit() or c == "+")
    if not tel.startswith("tel:+"): tel = "tel:+1" + tel[4:]

    items = "".join(
        f'<div class="item"><div><h3 class="hd">{esc(i["name"])}</h3><p>{esc(i["desc"])}</p></div>'
        + (f'<span class="tag">{esc(i["tag"])}</span>' if i.get("tag") else "") + "</div>"
        for i in s["items"])
    hours = ""
    if s.get("hours"):
        rows = "".join(f"<tr><td>{esc(d)}</td><td>{esc(h)}</td></tr>" for d, h in s["hours"])
        hours = f'<div class="card"><h3 class="hd">Hours</h3><table class="hours">{rows}</table>' + \
                (f'<p class="small">{esc(s["hours_note"])}</p>' if s.get("hours_note") else "") + "</div>"
    else:
        hours = f'<div class="card"><h3 class="hd">Hours</h3><p>{esc(s.get("hours_note","Check our Facebook page for this week’s hours and location."))}</p></div>'
    chips = "".join(f'<span class="chip">{esc(c)}</span>' for c in s.get("chips", []))
    social = f'<a class="btn btn-line" href="{esc(s["facebook"])}" target="_blank" rel="noopener">Facebook</a>' if s.get("facebook") else ""
    rating = f'<span class="badge"><span class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</span> {esc(s["rating"])} on Google &middot; {esc(s["reviews"])} reviews</span>' if s.get("rating") else ""
    by, contact = s["designer"], s["designer_contact"]

    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex, nofollow">
<title>{esc(s['name'])} — Website Concept Preview</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family={font_q}&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{{--bg:{bg};--panel:{panel};--ink:{ink};--muted:{muted};--a:{accent};--a2:{accent2};--line:color-mix(in srgb,var(--ink) 14%,transparent)}}
*{{box-sizing:border-box;margin:0;padding:0}}html{{scroll-behavior:smooth}}
body{{font-family:Inter,system-ui,sans-serif;background:var(--bg);color:var(--ink);line-height:1.6}}a{{color:inherit}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 22px}}.hd{{font-family:"{esc(head_font)}",Georgia,serif;font-weight:800;line-height:1.02}}
.concept{{background:var(--ink);color:var(--a2);font-size:13.5px;font-weight:600;text-align:center;padding:9px 14px;position:sticky;top:0;z-index:50}}
nav{{display:flex;justify-content:space-between;align-items:center;padding:22px 0}}.logo{{font-size:22px}}
nav ul{{display:flex;gap:24px;list-style:none;font-size:14.5px}}nav ul a{{text-decoration:none;color:var(--muted)}}
.hero{{padding:36px 0 80px}}.hg{{display:grid;grid-template-columns:1.1fr .9fr;gap:42px;align-items:center}}
.badge{{display:inline-flex;gap:10px;align-items:center;background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:7px 14px;font-size:13.5px;font-weight:600}}
.stars{{color:var(--a2);letter-spacing:2px}}
h1{{font-size:clamp(44px,7vw,84px);margin:20px 0}}h1 span{{color:var(--a)}}
.lede{{font-size:18px;color:var(--muted);max-width:520px}}.ctas{{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}}
.btn{{display:inline-block;padding:14px 22px;border-radius:12px;font-weight:700;text-decoration:none;font-size:15px}}
.btn-a{{background:var(--a);color:#fff}}.btn-line{{border:2px solid var(--ink)}}
.art{{aspect-ratio:1/1;border-radius:28px;position:relative;overflow:hidden;display:grid;place-items:center;color:rgba(255,255,255,.75);font-size:12.5px;letter-spacing:1.5px;text-transform:uppercase;
background:radial-gradient(circle at 30% 70%,color-mix(in srgb,var(--a2) 70%,transparent),transparent 50%),radial-gradient(circle at 75% 30%,color-mix(in srgb,var(--a) 80%,transparent),transparent 55%),linear-gradient(160deg,#2a211c,#120d0b)}}
.stamp{{position:absolute;bottom:20px;left:20px;background:var(--a2);color:#1b130c;padding:10px 14px;border-radius:12px;font-weight:700;font-size:14px;letter-spacing:0;text-transform:none}}
section{{padding:80px 0}}.kicker{{font-size:12.5px;font-weight:700;letter-spacing:2.2px;text-transform:uppercase;color:var(--a)}}
h2{{font-size:clamp(32px,4.6vw,50px);margin:10px 0 14px}}.sub{{color:var(--muted);max-width:560px}}
.menu-sec{{background:var(--panel);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}}
.menu{{margin-top:34px;display:grid;grid-template-columns:1fr 1fr;gap:0 48px}}
.item{{display:flex;justify-content:space-between;gap:18px;padding:18px 0;border-bottom:1px dashed var(--line)}}
.item h3{{font-size:21px;margin-bottom:3px}}.item p{{font-size:14.5px;color:var(--muted)}}
.tag{{flex-shrink:0;align-self:flex-start;font-size:12px;font-weight:700;border:1px solid var(--line);padding:4px 10px;border-radius:999px;white-space:nowrap}}
.note{{margin-top:18px;font-size:13px;color:var(--muted);font-style:italic}}
.info{{display:grid;grid-template-columns:1fr 1fr;gap:26px;margin-top:34px}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:22px;padding:28px}}.card h3{{font-size:24px;margin-bottom:12px}}
.hours{{width:100%;border-collapse:collapse;font-size:15px}}.hours td{{padding:9px 0;border-bottom:1px solid var(--line)}}.hours td:last-child{{text-align:right;color:var(--muted)}}
.small{{font-size:13.5px;color:var(--muted);margin-top:12px}}.row{{padding:12px 0;border-bottom:1px solid var(--line)}}
.row small{{display:block;font-size:12px;letter-spacing:1.4px;text-transform:uppercase;color:var(--muted)}}.row strong{{font-size:17px;font-weight:600}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}}.chip{{font-size:13px;border:1px solid var(--line);border-radius:999px;padding:6px 12px;color:var(--muted)}}
footer{{padding:40px 0 60px;color:var(--muted);font-size:13.5px;border-top:1px solid var(--line)}}footer .d{{margin-top:10px;font-size:12.5px}}
@media(max-width:860px){{nav ul{{display:none}}.hg,.info,.menu{{grid-template-columns:1fr}}}}
</style></head><body>
<div class="concept">Concept preview made for the owners of {esc(s['name'])} &middot; not the official website &middot; designed by {esc(by)}</div>
<div class="wrap"><nav><div class="logo hd">{esc(s['name'])}</div><ul><li><a href="#menu">{esc(s.get('menu_label','Menu'))}</a></li><li><a href="#visit">Hours &amp; location</a></li></ul></nav></div>
<header class="hero"><div class="wrap hg"><div>{rating}
<h1 class="hd">{s['headline_html']}</h1><p class="lede">{esc(s['lede'])}</p>
<div class="ctas"><a class="btn btn-a" href="{tel}">{esc(s.get('cta','Call to order'))}</a><a class="btn btn-line" href="{maps}" target="_blank" rel="noopener">Get directions</a></div></div>
<div class="art">Your best photo here<div class="stamp">{esc(s.get('stamp',''))}</div></div></div></header>
<section id="menu" class="menu-sec"><div class="wrap"><span class="kicker">{esc(s.get('menu_kicker','The menu'))}</span>
<h2 class="hd">{esc(s.get('menu_title','What people come back for.'))}</h2><p class="sub">The items customers mention most in their reviews.</p>
<div class="menu">{items}</div><p class="note">Concept note: full menu, prices and real photos would be added from the owner.</p></div></section>
<section id="visit"><div class="wrap"><span class="kicker">Come by</span><h2 class="hd">Hours &amp; location.</h2>
<div class="info">{hours}<div class="card"><h3 class="hd">Find us</h3>
<div class="row"><small>Address</small><strong>{esc(s['address'])}</strong></div>
<div class="row"><small>Phone</small><strong><a href="{tel}">{esc(s['phone'])}</a></strong></div>
<div class="chips">{chips}</div><div style="margin-top:20px;display:flex;gap:10px;flex-wrap:wrap"><a class="btn btn-a" href="{maps}" target="_blank" rel="noopener">Open in Google Maps</a>{social}</div></div></div></div></section>
<footer><div class="wrap"><div>{esc(s['name'])} &middot; {esc(s['city'])}</div>
<div class="d">This is an unsolicited concept design prepared by {esc(by)} ({esc(contact)}) to show the owners what a website could look like. It is not affiliated with or endorsed by {esc(s['name'])}. Details come from the public Google Maps listing and Facebook page and may need correcting.</div></div></footer>
</body></html>"""
    out = pathlib.Path(out_root) / s["slug"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    return out / "index.html"

if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent
    for f in sys.argv[1:]:
        print(build(json.loads(pathlib.Path(f).read_text()), root))
