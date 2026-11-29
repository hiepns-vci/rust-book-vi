"""So sánh bản dịch (rust-book/*.md) với bản gốc (rust-book/_en/*.md) để phát hiện dịch thiếu/lười.

Usage: python verify_translation.py [file1.md file2.md ...]   (mặc định: tất cả file trong _en)
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN = os.path.join(ROOT, "_en")
VI_CHARS = re.compile(r"[ăâđêôơưáàảãạấầẩẫậắằẳẵặéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ]", re.I)
EN_WORDS = re.compile(r"\b(the|is|are|and|of|to|that|this|with|you|we|it|in|for|when|which)\b", re.I)


def parse(path):
    text = open(path, encoding="utf-8").read()
    codes = [c.strip("\n") for c in re.findall(r"```[^\n]*\n(.*?)```", text, re.S)]
    prose = re.sub(r"```.*?```", "", text, flags=re.S)
    prose = re.sub(r"`[^`]*`", "", prose)
    prose = re.sub(r"\]\([^)]*\)", "]", prose)
    lines = prose.splitlines()
    headings = [l for l in lines if re.match(r"#{1,6} ", l)]
    items = [l for l in lines if re.match(r"\s*([-*]|\d+\.) ", l)]
    tables = [l for l in lines if l.lstrip().startswith("|")]
    paras = [p.strip() for p in re.split(r"\n\s*\n", prose) if p.strip() and not p.strip().startswith("<!--")]
    return dict(codes=codes, headings=headings, items=items, tables=tables, paras=paras,
                prose_len=sum(len(p) for p in paras))


def untranslated(paras):
    bad = []
    for p in paras:
        if p.startswith("#") or p.startswith("|") or p.startswith("!["):
            continue
        words = len(p.split())
        if words < 8:
            continue
        en_hits = len(EN_WORDS.findall(p))
        vi_hits = len(VI_CHARS.findall(p))
        if en_hits >= 4 and vi_hits < words * 0.15:
            bad.append(p[:90].replace("\n", " "))
    return bad


def check(name):
    en_path, vi_path = os.path.join(EN, name), os.path.join(ROOT, name)
    if not os.path.exists(vi_path):
        return ["MISSING"]
    e, v = parse(en_path), parse(vi_path)
    issues = []
    if len(e["codes"]) != len(v["codes"]):
        issues.append(f"code blocks {len(v['codes'])}/{len(e['codes'])}")
    else:
        changed = sum(1 for a, b in zip(e["codes"], v["codes"]) if a.strip() != b.strip())
        if changed:
            issues.append(f"{changed} code block(s) modified")
    for k in ("headings", "items", "tables"):
        if len(e[k]) != len(v[k]):
            issues.append(f"{k} {len(v[k])}/{len(e[k])}")
    pe, pv = len(e["paras"]), len(v["paras"])
    if pe and abs(pv - pe) / pe > 0.1:
        issues.append(f"paragraphs {pv}/{pe}")
    if e["prose_len"]:
        ratio = v["prose_len"] / e["prose_len"]
        if ratio < 0.85:
            issues.append(f"prose length ratio {ratio:.2f} (quá ngắn — có thể tóm tắt)")
    bad = untranslated(v["paras"])
    if bad:
        issues.append(f"{len(bad)} untranslated para(s): " + " || ".join(bad[:3]))
    return issues


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    names = sys.argv[1:] or sorted(f for f in os.listdir(EN) if f.endswith(".md"))
    fails = 0
    for n in names:
        iss = check(os.path.basename(n))
        if iss:
            fails += 1
            print(f"FAIL {n}: " + "; ".join(iss))
    print(f"\n{len(names) - fails}/{len(names)} OK")


if __name__ == "__main__":
    main()
