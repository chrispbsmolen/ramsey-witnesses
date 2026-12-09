"""Write phase3/coverage_VI_X.csv, phase3/COVERAGE_VI_X.md, the stored witnesses and the check records for Tables
VI, VII, VIII, IXa, IXb and X from a build of phase3/build_VI_X.py.

Usage: python3 phase3/make_VI_X.py BUILD SRC   (BUILD = the OUT folder of a checked build_VI_X.py run, SRC = its sources)

The construction, source, credit and storage of each row are taken from build_VI_X.py as it is now, rebuilt from SRC,
and each rebuilt witness must be byte for byte the one BUILD checked.

Every cell of the six tables with a lower side gets one row; general formulas are not cells (registration, Scope), and
their instances printed in the tables are. A cell with a witness is VERIFIED when its check record passes. A cell
without one is CITED, with the reason in its notes.

The survey's reference for a cell is taken from the transcription. Abbreviations are expanded as the survey's own
notes and captions expand them (the transcription records each in its note column); a reference slot printed "..."
gets the reference of the row's general formula (registration, decision 6).
"""
import csv
import hashlib
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATE = "2026-12-08"
TRANSCRIPTION = os.path.join(HERE, "cells_DS1rev18_tables_III_XIII.csv")
TABLES = ("VI", "VII", "VIII", "IXa", "IXb", "X")
PAGES = {"VI": "Table VI, p.30", "VII": "Table VII, p.31", "VIII": "Table VIII, p.35", "IXa": "Table IXa, p.36",
         "IXb": "Table IXb, p.36", "X": "Table X, p.41"}



def expansions(note):
    """The abbreviations a transcription note expands, as {code: reference}: "Fal9 = FRS9", "Ch1 abbreviates ChenCMN",
    and the caption letters "W/V/L = [We1, We2]/[VO, VO1]/[LidP, LidMPV]" (or "[VO],[VO1]")."""
    out = {}
    for m in re.finditer(r"(\S+) (?:=|abbreviates) ([A-Za-z0-9]+)\b", note):
        if "/" not in m.group(1):
            out[m.group(1)] = m.group(2)
    m = re.search(r"W/V/L = (\S.*?) \(caption\)", note)
    if m:
        parts = re.split(r"\]/\[", m.group(1).strip("[]"))
        if len(parts) != 3:
            raise SystemExit("STOP: caption expansion not read: " + note)
        for code, part in zip("WVL", parts):
            out[code] = ", ".join(x.strip() for x in re.split(r"\],\[|,", part))
    return out


# reference slots printed "..." (or blank): the row's general formula (registration, decision 6), and cells with no
# reference printed
SLOT = {
    ("VI", "W4", "C8"): ("YHZ1", "slot printed '...', the reference of the row's formula 3m-2 (Table VI)"),
    ("VI", "W5", "C8"): ("SuBB2", "slot printed '...', the reference of the row's formula 2m-1 (Table VI)"),
    ("VI", "W6", "C8"): ("SuBB2", "slot printed '...', the reference of the row's formula 3m-2 (Table VI)"),
    ("VI", "W8", "C8"): ("ChenCNZ", "slot printed '...', the reference of the row's formula 3m-2 (Table VI)"),
    ("VII", "B4", "C11"): ("FRS9", "slot printed '...', the row's formula 2m-1 (item 4.4.h)"),
    ("VIII", "W3", "W3"): ("", "no reference printed; R(W3,W3) = R(3,3) = 6"),
    ("IXa", "B1", "B1"): ("", "no reference printed; R(B1,B1) = R(3,3) = 6"),
    ("VIII", "W4", "W9"): ("item 5.2.b", "no reference printed; the value follows from item 5.2.b"),
    ("VIII", "W6", "W9"): ("item 5.2.b", "no reference printed; the value follows from item 5.2.b"),
    ("VIII", "W8", "W9"): ("item 5.2.b", "no reference printed; the value follows from item 5.2.b"),
    ("VIII", "W10", "W10"): ("item 5.2.b", "no reference printed; the value follows from item 5.2.b"),
}
for _m in range(7, 12):
    SLOT[("VII", "B2", f"C{_m}")] = ("FRS9", "slot printed '...' or blank, the row's formula 2m-1 (item 4.4.h)")
for _m in range(9, 12):
    SLOT[("VII", "B3", f"C{_m}")] = ("FRS9", "slot printed '...' or blank, the row's formula 2m-1 (item 4.4.h)")

NOT_BUILT = ("no strongly regular graph with these parameters was built here from a source read here, so the cell is "
             "CITED for now (Christopher Smolen, 8 Dec 2026)")
CITED = {(t, g, h): f"srg{p}, " + NOT_BUILT for t, g, h, p in (
    ("IXb", "B11", "B11", (45, 22, 10, 11)), ("IXb", "B23", "B26", (99, 48, 22, 24)),
    ("IXb", "B34", "B37", (143, 70, 33, 35)), ("IXb", "B47", "B50", (195, 96, 46, 48)),
    ("IXb", "B46", "B58", (209, 100, 45, 50)), ("IXb", "B56", "B56", (225, 112, 55, 56)),
    ("IXb", "B38", "B82", (243, 110, 37, 60)), ("IXb", "B69", "B71", (280, 135, 70, 60)))}


def survey_cells():
    out = []
    for r in csv.DictReader(open(TRANSCRIPTION, encoding="utf-8")):
        if r["table"] not in TABLES or r["kind"] == "formula":
            continue
        if r["kind"] == "exact":
            lower = int(r["value"])
        elif r["lower"]:
            lower = int(r["lower"])
        else:
            continue  # only an upper bound is printed
        key = (r["table"], r["G"], r["H"])
        page = PAGES[r["table"]]
        if key in SLOT:
            ref, how = SLOT[key]
        elif r["table"] == "IXb":
            ref, how = "NiRo3", "the table's caption (strongly regular graphs, items 5.3.k and 5.3.l)"
        else:
            exp = expansions(r["note"])
            codes = r["refs"].split(";")
            for c in codes:
                if len(c) == 1 and c not in exp:   # the caption letters W, V and L
                    raise SystemExit(f"STOP: {key}: reference {c} is an abbreviation the note does not expand")
            ref = "; ".join(exp.get(c, c) for c in codes)
            how = "the cell's reference as printed" + (f" ({r['refs'].replace(';', '-')}, expanded as in the "
                                                     "survey's note or caption)" if any(c in exp for c in codes)
                                                     else "")
        if not ref and key not in SLOT:
            raise SystemExit(f"STOP: no reference for {key}")
        out.append(dict(table=r["table"], G=r["G"], H=r["H"], value=lower, kind=r["kind"], ref=ref,
                        ref_from=f"{page}, {how}"))
    return out


def main():
    build, src = sys.argv[1], sys.argv[2]
    built = {(r["table"], r["G"], r["H"]): r for r in csv.DictReader(open(os.path.join(build, "VI_X_build.csv")))}
    sys.path.insert(0, HERE)
    import build_VI_X
    for m in build_VI_X.build_rows(src):
        b = built[(m["table"], m["G"], m["H"])]
        text = "\n".join(m["rows"]) + "\n"
        if hashlib.sha256(text.encode()).hexdigest() != b["sha256"]:
            raise SystemExit(f"STOP: rebuilt {b['id']} differs from the checked witness")
        b.update(construction=m["construction"], source=m["source"], file_credit=m["file_credit"],
                 stored=str(m["stored"]))
    wdir = os.path.join(HERE, "witnesses", "VI_X")
    os.makedirs(wdir, exist_ok=True)
    rows = []
    cells = survey_cells()
    keys = {(c["table"], c["G"], c["H"]) for c in cells}
    extra = [k for k in built if k not in keys]
    if extra:
        raise SystemExit(f"STOP: witnesses for no survey cell: {extra}")
    for c in cells:
        key = (c["table"], c["G"], c["H"])
        b = built.get(key)
        base = dict(table=c["table"], G=c["G"], H=c["H"], survey_value=c["value"], survey_kind=c["kind"],
                    survey_ref=c["ref"], survey_ref_from=c["ref_from"])
        if b is None:
            if key not in CITED:
                raise SystemExit(f"STOP: no witness and no reason for {key}")
            rows.append(dict(base, label="CITED", witness="", n="", sha256="", stored="", construction="",
                             source="", file_credit="", checks="", check_record="", notes=CITED[key]))
            continue
        if b["check"] != "PASS" or int(b["n"]) != c["value"] - 1:
            raise SystemExit(f"STOP: {key} check {b['check']}, n {b['n']}, survey {c['value']}")
        wsrc = os.path.join(build, "witnesses", b["id"] + ".colormat")
        stored = b["stored"] == "True"
        rec = f"intake/checks/{DATE}_phase3_{b['id']}"
        if not os.path.isdir(os.path.join(ROOT, rec)):
            shutil.copytree(os.path.join(build, "checks", b["id"]), os.path.join(ROOT, rec))
        if stored:
            shutil.copyfile(wsrc, os.path.join(wdir, b["id"] + ".colormat"))
        checks = ("both colors checked by two exact checkers (clique.c and gen0 for complete graphs, book.c and "
                  "book_count.py for books B_n with n >= 2, subg.c and the SAT encoding sat_sub.py for wheels, fans "
                  "and cycles), no symmetry reduction; planted copies found in each color where the pattern fits; "
                  "one-vertex-larger controls found a copy")
        if b["extension_notes"]:
            checks += " (" + b["extension_notes"] + ")"
        rows.append(dict(base, label="VERIFIED",
                         witness=f"phase3/witnesses/VI_X/{b['id']}.colormat" if stored else "",
                         n=b["n"], sha256=b["sha256"], stored="yes" if stored else "no",
                         construction=b["construction"], source=b["source"], file_credit=b["file_credit"],
                         checks=checks, check_record=rec,
                         notes=""))
        if not stored:
            raise SystemExit(f"STOP: {key} is not stored; every file used here has a license that allows it")
    cols = ["table", "G", "H", "survey_value", "survey_kind", "survey_ref", "survey_ref_from", "label", "witness", "n",
            "sha256", "stored", "construction", "source", "file_credit", "checks", "check_record", "notes"]
    with open(os.path.join(HERE, "coverage_VI_X.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    cnt = Counter((r["table"], r["label"]) for r in rows)
    with open(os.path.join(HERE, "COVERAGE_VI_X.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 3 coverage, Tables VI to X (8 December 2026)\n\n")
        f.write("Every cell of the survey's Tables VI, VII, VIII, IXa, IXb and X (DS1 rev. 18, pp.30-41) with a lower "
                "side. General formulas are not cells; their instances printed in the tables are. The full rows, with "
                "sources and pages, are in `coverage_VI_X.csv`.\n\n")
        f.write("| table | label | cells |\n|---|---|---:|\n")
        for (t, l), v in sorted(cnt.items(), key=lambda kv: (TABLES.index(kv[0][0]), kv[0][1])):
            f.write(f"| {t} | {l} | {v} |\n")
        f.write("\n| table | G | H | survey | label | n | witness or reason |\n|---|---|---|---:|---|---:|---|\n")
        for r in rows:
            what = r["witness"] and f"`{r['witness']}`" or (r["sha256"] and f"not stored, SHA-256 {r['sha256'][:16]}..."
                                                            or r["notes"])
            f.write(f"| {r['table']} | {r['G']} | {r['H']} | {r['survey_value']} | {r['label']} | {r['n']} | {what} |\n")
    print(cnt)


if __name__ == "__main__":
    main()
