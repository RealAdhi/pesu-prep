#!/usr/bin/env python3
"""Inventory every PDF/PPTX/DOCX under one or more folders and find duplicate / superset versions.

Usage:
  python3 inventory.py <folder> [<folder> ...] --text-dir <dir> --out inventory.md

For every document it records: pages, extractable text chars on the first pages (0 => scanned,
read as images), session/year strings found inside (e.g. "Aug – Dec 2026", "2022"), course
codes (UE24CS343AB1...), and a 200-char opening snippet. Page texts are saved to --text-dir
as <id>.txt (form-feed separated) for later reading.

Then it compares every pair of documents by their sets of normalised page texts:
  IDENTICAL  - same page set
  SUPERSET   - A has every text page of B plus more  -> prefer A
  OVERLAP x% - share x% of B's text pages           -> inspect both
Pages with < 30 chars of text (figure-only) are ignored in the comparison.
.pptx/.docx are converted to PDF first with LibreOffice if available.
"""
import sys, re, subprocess, pathlib, hashlib, shutil, collections

def norm(t): return re.sub(r"\s+", " ", t).strip()

def to_pdf(p, tmp):
    if p.suffix.lower() == ".pdf":
        return p
    lo = shutil.which("soffice") or shutil.which("libreoffice")
    if not lo:
        return None
    # One folder per source file, so same-named decks in different folders never overwrite each other
    # and a stale PDF from an earlier run is never mistaken for a fresh conversion.
    d = tmp / hashlib.md5(str(p.resolve()).encode()).hexdigest()[:8]
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    subprocess.run([lo, "--headless", "--convert-to", "pdf", "--outdir", str(d), str(p)], capture_output=True, timeout=300)
    q = d / (p.stem + ".pdf")
    return q if q.exists() else None

def main():
    args = sys.argv[1:]
    tdir = pathlib.Path("inventory_text")
    if "--text-dir" in args:
        i = args.index("--text-dir"); tdir = pathlib.Path(args[i + 1]); args = args[:i] + args[i + 2:]
    if "--out" in args:
        # Write UTF-8 directly: PowerShell 5.1 `>` re-encodes as UTF-16 and cp1252 stdout crashes on Σ, →, ≤ ...
        i = args.index("--out"); outp = pathlib.Path(args[i + 1]); args = args[:i] + args[i + 2:]
        outp.parent.mkdir(parents=True, exist_ok=True)
        sys.stdout = open(outp, "w", encoding="utf-8", newline="\n")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
    tdir.mkdir(parents=True, exist_ok=True)
    tmp = tdir / "_converted"; tmp.mkdir(exist_ok=True)
    tdir_abs = tdir.resolve()
    docs = []
    for root in args:
        rp = pathlib.Path(root)
        for p in ([rp] if rp.is_file() else sorted(rp.rglob("*"))):
            if p.suffix.lower() not in (".pdf", ".pptx", ".ppt", ".docx", ".doc") or p.name.startswith("~$"):
                continue
            if tdir_abs in p.resolve().parents:  # our own text/converted output, if --text-dir sits inside a scanned folder
                continue
            pdf = to_pdf(p, tmp)
            if not pdf:
                docs.append(dict(path=p, err="could not convert")); continue
            info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
            pages = int(re.search(r"Pages:\s+(\d+)", info).group(1)) if "Pages:" in info else 0
            txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
            pts = [norm(x) for x in txt.split("\f")][:pages]
            did = hashlib.md5(str(p).encode()).hexdigest()[:8]
            (tdir / f"{did}.txt").write_text(txt, encoding="utf-8")
            head = " ".join(pts[:3])
            sess = sorted(set(re.findall(r"(?:Aug|Jan|Feb|Jul)\w*\s*[–-]\s*\w+\s*20\d\d|20[12]\d", " ".join(pts[:4]))))[:4]
            codes = sorted(set(re.findall(r"UE\d\d[A-Z]{2}\d{3}[A-Z0-9]*", " ".join(pts))))[:4]
            docs.append(dict(path=p, id=did, pages=pages, chars=len(head), sess=sess, codes=codes,
                             snippet=head[:200], pset={x for x in pts if len(x) >= 30}))
    print("# Inventory\n")
    print("| id | file | pages | text? | session/year | codes | opening |")
    print("|---|---|---|---|---|---|---|")
    for d in docs:
        if "err" in d:
            print(f"| - | {d['path']} | ? | ERROR {d['err']} | | | |"); continue
        scanned = "SCANNED (read as images)" if d["chars"] < 40 else "yes"
        print(f"| {d['id']} | {d['path']} | {d['pages']} | {scanned} | {', '.join(d['sess'])} | {', '.join(d['codes'])} | {d['snippet'][:120].replace('|','/')} |")
    print("\n# Version relationships\n")
    ok = [d for d in docs if "pset" in d and d["pset"]]
    for i, a in enumerate(ok):
        for b in ok[i + 1:]:
            inter = len(a["pset"] & b["pset"])
            if not inter:
                continue
            if a["pset"] == b["pset"]:
                rel = "IDENTICAL"
            elif a["pset"] >= b["pset"]:
                rel = f"SUPERSET: {a['path'].name} contains all of {b['path'].name} (+{len(a['pset'] - b['pset'])} pages)"
            elif b["pset"] >= a["pset"]:
                rel = f"SUPERSET: {b['path'].name} contains all of {a['path'].name} (+{len(b['pset'] - a['pset'])} pages)"
            else:
                small = min(len(a["pset"]), len(b["pset"]))
                pct = 100 * inter // small
                if pct < 10:
                    continue
                rel = f"OVERLAP {pct}% (of the smaller)"
            print(f"- {a['path']}  <->  {b['path']}: {rel}")

if __name__ == "__main__":
    main()
