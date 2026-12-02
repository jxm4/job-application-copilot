"""Resume module. resume.yaml is the only source of experience facts.

  extract FILE                                     plain text of a PDF/DOCX (the agent then structures it)
  build   --workspace DIR [--variant NAME]         resume.yaml -> JSON + DOCX + PDF in Resumes/Master/<variant>/
  render  --workspace DIR --json J --out DIR       render an approved tailored JSON to DOCX + PDF
  diff    --base A.json --new B.json               what tailoring changed
  check   --workspace DIR --json J [--pdf P]       truth check (employers, dates, numbers, skills) + page check
  review  --json J [--jd JD.txt]                   keyword coverage, quantified bullets, length, ATS safety
"""
import argparse
import copy
import difflib
import json
import re
import sys
from pathlib import Path

import yaml

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
STOP = set("""a an and are as at be by for from in is it of on or our that the their this to we will with you your who
have has work working team teams role job experience years year strong ability skills including across using use new
help build plus must should can all more other into what about company business within such any not but they us how
knowledge understanding required preferred requirements responsibilities looking join""".split())


def load_yaml(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}


def plain(s):
    return re.sub(r"\*+", "", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", str(s or "")))


def numbers(s):
    return set(re.findall(r"\d+(?:\.\d+)?", plain(s).replace(",", "")))


def when(v):
    v = str(v or "")
    m = re.fullmatch(r"(\d{4})-(\d{2})", v)
    return f"{MONTHS[int(m[2]) - 1]} {m[1]}" if m else v


def span(e):
    return " – ".join(x for x in (when(e.get("start")), when(e.get("end"))) if x)


def context(workspace):
    root = Path(workspace).expanduser().resolve()
    p = load_yaml(root / "profile.yaml")
    ws = (root / (p.get("workspace") or ".")).resolve()
    rcfg = p.get("resume") or {}
    return p, ws, rcfg, load_yaml(ws / rcfg.get("source", "resume.yaml"))


# ---------------- build ----------------
def to_json(r, base, variant=None, icons=False):
    """resume.yaml + variant -> template JSON. Layout (settings, section order) comes from resume_base.json."""
    v = variant or {}
    pick = v.get("bullet_ids")

    def bullets(e):
        bs = e.get("bullets") or []
        if pick is None:
            return [b["text"] for b in bs]
        by_id = {b["id"]: b["text"] for b in bs}
        return [by_id[i] for i in pick if i in by_id]

    def entry(e, org, role, sub=""):
        return {"org": e.get(org, ""), "role": role, "date": span(e), "location": e.get("location", ""),
                "subtitle": sub, "bullets": bullets(e)}

    titles = v.get("titles") or {}
    exp = []
    for e in r.get("experience") or []:
        t = titles.get(e["id"], e["title"])
        if t not in [e["title"], *(e.get("allowed_titles") or [])]:
            sys.exit(f"Title '{t}' for {e['id']} is not confirmed in resume.yaml allowed_titles")
        exp.append(entry(e, "employer", t))
    skills = r.get("skills") or []
    order = v.get("skills_order") or [s["group"] for s in skills]
    skills = sorted(skills, key=lambda s: order.index(s["group"]) if s["group"] in order else 99)
    edu = [entry(e, "institution", "", " in ".join(x for x in (e.get("degree"), e.get("field")) if x))
           for e in r.get("education") or []]
    proj = [entry(e, "name", "") for e in r.get("projects") or []]
    built = {
        "Skills": {"type": "skills", "items": [{"label": s["group"], "text": ", ".join(i["name"] for i in s["items"])} for s in skills]},
        "Work Experience": {"type": "entries", "items": exp},
        "Projects": {"type": "entries", "items": [e for e in proj if e["bullets"] or pick is None]},
        "Education": {"type": "entries", "items": edu},
        "Certifications": {"type": "entries", "items": [
            {"org": c["name"], "role": c.get("issuer", ""), "date": when(c.get("date")), "location": "", "subtitle": "", "bullets": []}
            for c in r.get("certifications") or []]},
    }
    names = [s["title"] for s in base["sections"]]
    for extra in ("Projects", "Certifications"):      # not in the base layout: goes just before Education / last
        if extra not in names:
            names.insert(names.index("Education") if extra == "Projects" and "Education" in names else len(names), extra)
    c = r["contact"]
    contacts = [("location", c.get("location"), ""), ("phone", c.get("phone"), "tel:" + re.sub(r"[^\d+]", "", c.get("phone") or "")),
                ("email", c.get("email"), "mailto:" + (c.get("email") or ""))]
    contacts += [(l.get("type", "none"), l["text"], l.get("url", "")) for l in c.get("links") or []]
    return {"settings": copy.deepcopy(base["settings"]), "name": c["name"],
            "contacts": [{"icon": i if icons else "none", "text": t, "link": u if t else ""} for i, t, u in contacts if t],
            "summary": v.get("summary") or r.get("summary", ""),
            "sections": [{"title": n, "hidden": False, **built[n]} for n in names if built.get(n, {}).get("items")]}


# ---------------- render ----------------
def render_docx(data, out):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
    from docx.shared import Mm, Pt, RGBColor
    d, st = Document(), data["settings"]
    s = d.sections[0]
    s.page_width, s.page_height = (Mm(210), Mm(297)) if st.get("paper") == "a4" else (Mm(215.9), Mm(279.4))
    s.left_margin = s.right_margin = Mm(st.get("padX", 12))
    s.top_margin = s.bottom_margin = Mm(st.get("padY", 10))
    base = d.styles["Normal"]
    base.font.name, base.font.size = "Cambria", Pt(10.5)
    base.paragraph_format.space_after = base.paragraph_format.space_before = Pt(0)
    h = d.styles["Heading 1"]
    h.font.name, h.font.size, h.font.bold, h.font.color.rgb = "Cambria", Pt(12), True, RGBColor(0, 0, 0)
    h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(8), Pt(2)

    def rich(par, text):
        for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", str(text))):
            if part:
                par.add_run(plain(part)).bold = bool(i % 2)
        return par

    name = d.add_paragraph()
    name.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = name.add_run(data["name"])
    run.bold, run.font.size = True, Pt(22)
    con = d.add_paragraph(" | ".join(c["text"] for c in data["contacts"]))
    con.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if data.get("summary"):
        d.add_heading("Summary", 1)
        rich(d.add_paragraph(), data["summary"])
    for sec in data["sections"]:
        d.add_heading(sec["title"], 1)
        for it in sec["items"]:
            if sec["type"] == "skills":
                rich(d.add_paragraph(), f"**{it['label']}:** {it['text']}")
                continue
            par = d.add_paragraph()
            par.paragraph_format.tab_stops.add_tab_stop(s.page_width - s.left_margin - s.right_margin, WD_TAB_ALIGNMENT.RIGHT)
            par.paragraph_format.keep_with_next = bool(it["bullets"] or it["subtitle"])
            par.add_run(it["org"]).bold = True
            par.add_run((", " + it["role"]) if it["role"] else "")
            par.add_run("\t" + " | ".join(x for x in (it["date"], it["location"]) if x))
            if it["subtitle"]:
                d.add_paragraph().add_run(it["subtitle"]).italic = True
            for b in it["bullets"]:
                rich(d.add_paragraph(style="List Bullet"), b)
    d.core_properties.author = d.core_properties.title = data["name"]
    d.save(out)


def render_pdf(data, template, out):
    """Headless browser print of resume_template.html. Tries A4, then US Letter; returns (paper, pages)."""
    from playwright.sync_api import sync_playwright
    tpl = Path(template).read_text(encoding="utf-8")
    size = {"a4": ("210mm", "297mm", 794, 1123), "letter": ("8.5in", "11in", 816, 1056)}
    with sync_playwright() as pw:
        browser, errors = None, []
        for kw in ({"channel": "chrome"}, {"channel": "msedge"}, {}):      # installed browser first
            try:
                browser = pw.chromium.launch(**kw)
                break
            except Exception as e:
                errors.append(str(e).splitlines()[0])
        if browser is None:
            raise RuntimeError("No browser for PDF. Install Chrome or run: python -m playwright install chromium. " + " | ".join(errors))
        for paper in ("a4", "letter"):
            d = copy.deepcopy(data)
            d["settings"]["paper"] = paper
            w, h, vw, vh = size[paper]
            page = browser.new_page(viewport={"width": vw, "height": vh})
            html = tpl.replace("__RESUME_TITLE__", re.sub(r"[<>&]", "", data["name"]))
            page.set_content(html.replace("__RESUME_JSON__", json.dumps(d, ensure_ascii=False).replace("</", "<\\/")))
            page.wait_for_selector('body[data-ready="1"]', state="attached")
            n = page.locator(".page").count()
            if n == 1 or paper == "letter":
                break
            page.close()
        page.pdf(path=str(out), width=w, height=h, print_background=True,
                 margin=dict.fromkeys(("top", "bottom", "left", "right"), "0"))
        browser.close()
    return paper, n


def render_all(data, ws, p, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    stem = (p.get("identity") or {}).get("upload_filename") or data["name"]
    (out / "resume.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    render_docx(data, out / f"{stem}.docx")
    print(f"docx: {out / (stem + '.docx')}")
    limit = int((p.get("resume") or {}).get("max_pages", 1))
    paper, pages = render_pdf(data, ws / "resume_template.html", out / f"{stem}.pdf")
    print(f"pdf: {out / (stem + '.pdf')}\npaper: {paper}\npages: {pages}")
    if pages > limit:
        print(f"TOO LONG: {pages} pages, limit {limit}. Drop the least relevant bullets; never shrink fonts or margins.")
        return 1
    return 0


# ---------------- checks ----------------
def data_bullets(data):
    return [b for s in data["sections"] if s["type"] == "entries" for e in s["items"] for b in e["bullets"]]


def truth_problems(data, r):
    """Every employer, title, date, number and skill in the JSON must exist in resume.yaml."""
    bad = []
    exp = {e["employer"]: [] for e in r.get("experience") or []}
    for e in r.get("experience") or []:
        exp[e["employer"]].append(e)
    if data["name"] != r["contact"]["name"]:
        bad.append("name differs from resume.yaml")
    known = {i["name"].lower() for g in r.get("skills") or [] for i in g["items"]}
    for s in data["sections"]:
        if s["title"] == "Work Experience":
            for e in s["items"]:
                src = [x for x in exp.get(e["org"], []) if span(x) == e["date"]
                       and e["role"] in [x["title"], *(x.get("allowed_titles") or [])]]
                if not src:
                    bad.append(f"employer/title/dates not in resume.yaml: {e['org']} / {e['role']} / {e['date']}")
                    continue
                allowed = numbers(json.dumps(src, ensure_ascii=False, default=str))
                for b in e["bullets"]:        # numbers must come from the same job, not another one
                    if numbers(b) - allowed:
                        bad.append(f"number {sorted(numbers(b) - allowed)} not under {e['org']}: {plain(b)[:70]}")
        elif s["type"] == "skills":
            for it in s["items"]:
                bad += [f"skill not in resume.yaml: {x.strip()}" for x in it["text"].split(",")
                        if x.strip() and x.strip().lower() not in known]
        else:
            allowed = numbers(json.dumps([r.get(k) for k in ("projects", "education", "certifications")], ensure_ascii=False, default=str))
            for e in s["items"]:
                if numbers(json.dumps(e, ensure_ascii=False)) - allowed:
                    bad.append(f"number not in resume.yaml under {s['title']}: {e['org']}")
    extra = numbers(data.get("summary")) - numbers(json.dumps(r, ensure_ascii=False, default=str))
    if extra:
        bad.append(f"summary number(s) not in resume.yaml: {sorted(extra)}")
    return bad


def check(data, r, pdf, limit):
    bad = truth_problems(data, r)
    if pdf:
        from pypdf import PdfReader
        pages = PdfReader(pdf).pages
        text = " ".join(pg.extract_text() for pg in pages)
        if len(pages) > limit:
            bad.append(f"{len(pages)} pages, limit {limit}")
        if data["name"].lower().replace(" ", "") not in text.lower().replace(" ", ""):
            bad.append("PDF text is not machine-readable (name not found)")
    print("\n".join("PROBLEM: " + b for b in bad) if bad else "check: OK")
    print("Numbers, employers, titles, dates and skills are checked. Wording is not: read the diff.")
    return int(bool(bad))


def review(data, jd):
    bl = data_bullets(data)
    text = plain(json.dumps(data, ensure_ascii=False)).lower()
    quant = sum(bool(numbers(b)) for b in bl)
    words = len(re.findall(r"\w+", " ".join([data.get("summary", "")] + bl)))
    longb = [plain(b)[:60] for b in bl if len(plain(b)) > 260]
    titles = {s["title"] for s in data["sections"]}
    ats = [m for ok, m in ((any("@" in c["text"] for c in data["contacts"]), "no email in contacts"),
                           ("Work Experience" in titles, "no 'Work Experience' heading"),
                           ("Education" in titles, "no 'Education' heading"),
                           (all(c["icon"] == "none" for c in data["contacts"]), "contact icons are on (graphics)")) if not ok]
    q = quant / len(bl) if bl else 0
    parts = {"quantified bullets": round(30 * min(1, q / 0.7)), "length": 15 if 200 <= words <= 650 else 7,
             "ATS safety": max(0, 15 - 5 * len(ats))}
    if jd:
        freq = {}
        for w in re.findall(r"[a-z][a-z0-9+#./-]{2,}", jd.lower()):
            w = w.strip("./-")
            if w not in STOP and len(w) > 2:
                freq[w] = freq.get(w, 0) + 1
        top = sorted(freq, key=lambda w: (-freq[w], w))[:25]
        hit = [w for w in top if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", text)]
        parts["keyword coverage"] = round(40 * len(hit) / len(top)) if top else 0
        print("In resume: " + ", ".join(hit) + "\nJD words not in resume (add only if true): " + ", ".join(w for w in top if w not in hit))
    total = sum(parts.values())
    print(f"Score: {total}/{100 if jd else 60}" + ("" if jd else " (no JD given, keyword coverage not scored)"))
    for k, v in parts.items():
        print(f"  {k}: {v}")
    print(f"Quantified bullets: {quant}/{len(bl)} | words: {words}")
    for m in ats + [f"long bullet: {b}..." for b in longb] + [f"no number: {plain(b)[:60]}..." for b in bl if not numbers(b)]:
        print("  fix: " + m)
    return 0


def lines(d):
    out = ["SUMMARY: " + plain(d.get("summary"))]
    for s in d["sections"]:
        for it in s["items"]:
            if s["type"] == "skills":
                out.append(f"SKILLS {it['label']}: {it['text']}")
            else:
                out.append(f"{it['org']} / {it['role']} / {it['date']}")
                out += ["  - " + plain(b) for b in it["bullets"]]
    return out


def extract(path):
    if path.lower().endswith(".docx"):
        from docx import Document
        d = Document(path)
        print("\n".join(p.text for p in d.paragraphs))
        for t in d.tables:
            for row in t.rows:
                print(" | ".join(c.text for c in row.cells))
    elif path.lower().endswith(".pdf"):
        from pypdf import PdfReader
        text = "\n".join(pg.extract_text() for pg in PdfReader(path).pages)
        if len(text.strip()) < 100:
            sys.exit("Almost no text found: this looks like a scanned PDF. Ask for a DOCX or use the interview.")
        print(text)
    else:
        sys.exit("Supported: .pdf, .docx")
    return 0


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("extract").add_argument("file")
    specs = {"build": ["--workspace", "--variant"], "render": ["--workspace", "--json", "--out"], "diff": ["--base", "--new"],
             "check": ["--workspace", "--json", "--pdf"], "review": ["--json", "--jd"]}
    for cmd, opts in specs.items():
        sp = sub.add_parser(cmd)
        for o in opts:
            sp.add_argument(o, required=o not in ("--variant", "--pdf", "--jd"))
    a = ap.parse_args()
    js = lambda f: json.loads(Path(f).read_text(encoding="utf-8"))
    if a.cmd == "extract":
        return extract(a.file)
    if a.cmd == "diff":
        print("\n".join(difflib.unified_diff(lines(js(a.base)), lines(js(a.new)), "current", "proposed", lineterm="", n=1)) or "no changes")
        return 0
    if a.cmd == "review":
        return review(js(a.json), Path(a.jd).read_text(encoding="utf-8") if a.jd else "")
    p, ws, rcfg, r = context(a.workspace)
    if a.cmd == "check":
        return check(js(a.json), r, a.pdf, int(rcfg.get("max_pages", 1)))
    if a.cmd == "render":
        data = js(a.json)
        bad = truth_problems(data, r)
        if bad:
            sys.exit("Not rendered. " + "\n".join(bad))
        return render_all(data, ws, p, a.out)
    variants = rcfg.get("variants") or {}
    if a.variant and a.variant not in variants:
        sys.exit(f"Unknown variant '{a.variant}'. Defined: {sorted(variants)}")
    base, rc = js(ws / "resume_base.json"), 0
    for name in [a.variant] if a.variant else (list(variants) or ["default"]):
        print(f"== {name}")
        data = to_json(r, base, variants.get(name), bool(rcfg.get("icons", False)))
        bad = truth_problems(data, r)
        if bad:
            print("\n".join("PROBLEM: " + b for b in bad))
            rc = 1
            continue
        rc |= render_all(data, ws, p, ws / "Resumes" / "Master" / name)
    return rc


if __name__ == "__main__":
    sys.exit(main())
