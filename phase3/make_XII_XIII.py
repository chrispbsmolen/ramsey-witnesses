"""Write phase3/coverage_XII_XIII.csv, phase3/COVERAGE_XII_XIII.md, the stored witnesses and the check records for
Tables XII and XIII from a checked build of phase3/build_XII_XIII.py.

Usage: python3 phase3/make_XII_XIII.py BUILD   (BUILD = the OUT folder of a checked build_XII_XIII.py run)

Each witness is rebuilt here from build_XII_XIII.py as it is now and must be byte for byte the one BUILD checked.
Every cell of the two tables with a lower side gets one row; general formulas are not cells (registration, Scope), and
the three values Table XII prints in its general-results column (R(C4,C4,Ck) for k = 8, 9, 10) are (registration,
decision 4). A cell is VERIFIED when its witness's check record passes. Cells that are already rows elsewhere point
there and are not counted twice. The C3 cells are the classical cells Rk(3) of table/cells.csv, the k = 3 cells of
Table XIII are the diagonal cells of Table XII, and R6(C4) is the intake cell of table/cells.csv.

For survey references, Table XII prints a reference in each cell (abbreviations expanded as the survey's own notes expand
them, recorded in the transcription's note column). Table XIII prints none; its references are those of item 6.3.2.a
(pp.62-63) and, where 6.3.2.a points there, items 6.3.2.e, 6.3.2.f and 6.3.2.l (p.63).
"""
import csv
import hashlib
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATE = "2026-12-09"
TRANSCRIPTION = os.path.join(HERE, "cells_DS1rev18_tables_III_XIII.csv")

# Table XIII references (survey item 6.3.2.a, pp.62-63; 6.3.2.e, f, l, p.63), keyed by (k, m), for the cells whose
# references are given there; the k = 3 and m = 3 cells point to their other rows.
XIII_REF = {
    (4, 4): ("Ex2", "item 6.3.2.a, p.63, prints 'R4(C4) = 18 [Ex2] [SunYLZ1]', the lower bound's reference"),
    (4, 5): ("6.3.2.l", "item 6.3.2.a, p.62, says 'The lower bounds for m = 5, 7 are implied by 6.3.2.l' (BoEr)"),
    (4, 6): ("SunYJLS", "item 6.3.2.a, p.63, prints '18 <= R4(C6) <= 20 [SunYJLS] [ZhaSW]'"),
    (4, 7): ("6.3.2.l", "item 6.3.2.a, p.62, says 'The lower bounds for m = 5, 7 are implied by 6.3.2.l' (BoEr)"),
    (4, 8): ("SunYXL; SunYJLS", "items 6.3.2.e and 6.3.2.f, p.63, both give 20 for k = 4 and C8 "
                                "(m = 4 in the items' C_2m; registration, decision 2)"),
    (5, 4): ("LaWo1", "item 6.3.2.a, p.63, prints '27 <= R5(C4) <= 29 [LaWo1]'"),
    (5, 5): ("6.3.2.l", "item 6.3.2.a, p.62, says 'The lower bounds for m = 5, 7 are implied by 6.3.2.l' (BoEr)"),
    (5, 6): ("SunYJLS", "item 6.3.2.a, p.63, prints 'R5(C6) = 26 [SunYJLS] [SunYW]', the lower bound's reference"),
    (5, 7): ("6.3.2.l", "item 6.3.2.a, p.62, says 'The lower bounds for m = 5, 7 are implied by 6.3.2.l' (BoEr)"),
    (5, 8): ("SunYJLS", "item 6.3.2.f, p.63, k^2 + 2m - k = 28 for k = 5 and C8 "
                        "(m = 4 in the item's C_2m; registration, decision 2)"),
    (6, 4): ("Ex22", "item 6.3.2.a, p.63, prints '34 <= R6(C4) <= 38 [Ex22] [Boza8]'"),
    (6, 5): ("6.3.2.l", "item 6.3.2.a, p.62, says 'The lower bounds for m = 5, 7 are implied by 6.3.2.l' (BoEr)"),
    (6, 7): ("6.3.2.l", "item 6.3.2.a, p.62, says 'The lower bounds for m = 5, 7 are implied by 6.3.2.l' (BoEr)"),
}
CHECKS = ("every color checked by two exact checkers (clique.c and gen0 for C3; subg.c and the SAT encoding sat_sub.py "
          "for longer cycles; for an odd cycle in a bipartite color, bipartite.c and bipartite.py, registration "
          "Amendment 5), no symmetry reduction; planted copies found in every color; one-vertex-larger controls "
          "found a copy in every color")
LYZ_CREDIT = "Sun Yongqi, Yang Yuansheng, Lin Xiaohui, Zheng Wenping (printed in SunYLZ2, transcribed here)"


def expansions(note):
    return {m.group(1): m.group(2) for m in re.finditer(r"(\S+) abbreviates ([A-Za-z0-9]+)\b", note)}


def cycles_of(r):
    """The cell as a list of cycles. Table XII prints it, and Table XIII names it by k colors and C_m."""
    if r["table"] == "XII":
        return r["G"]
    m = re.fullmatch(r"(\d+) colors, C(\d+)", r["G"])
    if not m:
        raise SystemExit("STOP: Table XIII cell not read: " + r["G"])
    return ",".join([f"C{m.group(2)}"] * int(m.group(1)))


def survey_cells():
    out = []
    for r in csv.DictReader(open(TRANSCRIPTION, encoding="utf-8")):
        if r["table"] not in ("XII", "XIII") or r["kind"] == "formula":
            continue
        lower = int(r["value"]) if r["kind"] == "exact" else int(r["lower"])
        cyc = cycles_of(r)
        if r["table"] == "XII":
            exp = expansions(r["note"])
            codes = r["refs"].split(";")
            ref = "; ".join(exp.get(c, c) for c in codes)
            where = "Table XII, p.61, general results" if "general" in r["row_label"] else "Table XII, p.61"
            how = f"{where}, the cell's reference as printed" + (
                f" ({r['refs'].replace(';', '/')}, expanded as in the survey's note)" if any(c in exp for c in codes)
                else "")
        else:
            k, m = len(cyc.split(",")), int(cyc.split(",")[0][1:])
            if k == 3 or m == 3:
                ref, how = None, ("Table XIII, p.62; item 6.3.2.a refers row k = 3 to 6.3.1 and column m = 3 to 6.1, "
                                  "so the reference is that of " + ("the classical cell (Table XIa)" if m == 3
                                                                   else "the Table XII cell"))
            else:
                ref, how = XIII_REF[(k, m)]
                how = "Table XIII, p.62; " + how
        out.append(dict(table=r["table"], cycles=cyc, value=lower, kind=r["kind"], ref=ref, ref_from=how))
    xii = {c["cycles"]: c["ref"] for c in out if c["table"] == "XII"}
    for c in out:
        if c["ref"] is None:
            cyc = c["cycles"].split(",")
            c["ref"] = classical_row(len(cyc))[1]["survey_ref"] if cyc[0] == "C3" else xii[c["cycles"]]
    return out


def classical_row(k):
    name = ",".join(["3"] * k)
    for c in csv.DictReader(open(os.path.join(ROOT, "table", "cells.csv"), encoding="utf-8")):
        if c["cell"] == name:
            return name, c
    raise SystemExit("STOP: no classical cell " + name)


def main():
    build = sys.argv[1]
    sys.path.insert(0, HERE)
    import build_XII_XIII as B
    built = {r["cycles"]: r for r in csv.DictReader(open(os.path.join(build, "XII_XIII_build.csv")))}
    meta = {row[2]: row for row in B.ROWS}
    for cyc, b in built.items():
        C = meta[cyc][6]()
        n = len(C)
        text = "".join("".join("0" if i == j else str(C[i][j]) for j in range(n)) + "\n" for i in range(n))
        if hashlib.sha256(text.encode()).hexdigest() != b["sha256"]:
            raise SystemExit(f"STOP: rebuilt {b['id']} differs from the checked witness")
    wdir = os.path.join(HERE, "witnesses", "XII_XIII")
    os.makedirs(wdir, exist_ok=True)
    rows = []
    for c in survey_cells():
        k = len(c["cycles"].split(","))
        m = int(c["cycles"].split(",")[0][1:])
        same = len(set(c["cycles"].split(","))) == 1
        base = dict(table=c["table"], cycles=c["cycles"], survey_value=c["value"], survey_kind=c["kind"],
                    survey_ref=c["ref"], survey_ref_from=c["ref_from"])
        empty = dict(witness="", n="", sha256="", stored="", construction="", source="", file_credit="", checks="",
                     check_record="")
        if same and m == 3:
            name, cl = classical_row(k)
            rows.append(dict(base, label="SAME AS CLASSICAL CELL", **empty,
                             notes=f"Rk(C3) = Rk(3); see table/cells.csv row \"{name}\" ({cl['status_now']}; "
                                   f"witness {cl['best_witness']})"))
            continue
        if c["table"] == "XIII" and k == 3:
            rows.append(dict(base, label="SAME AS TABLE XII CELL", **empty,
                             notes=f"R3(C{m}) = R(C{m},C{m},C{m}); see the Table XII row {c['cycles']} above"))
            continue
        if c["table"] == "XIII" and (k, m) == (6, 4):
            rows.append(dict(base, label="SAME AS INTAKE CELL", **empty,
                             notes="the construction behind the survey's 34 [Ex22] was not looked up here; table/cells.csv row "
                                   "\"C4,C4,C4,C4,C4,C4\" holds a checked witness on 36 vertices (R6(C4) >= 37, "
                                   "intake 2026-12-09, GitHub issue #5)"))
            continue
        b = built.get(c["cycles"])
        if b is None:
            raise SystemExit(f"STOP: no witness for {c['table']} {c['cycles']}")
        if b["check"] != "PASS" or int(b["n"]) != c["value"] - 1:
            raise SystemExit(f"STOP: {b['id']} check {b['check']}, n {b['n']}, survey {c['value']}")
        rec = f"intake/checks/{DATE}_phase3_{b['id']}"
        if not os.path.isdir(os.path.join(ROOT, rec)):
            shutil.copytree(os.path.join(build, "checks", b["id"]), os.path.join(ROOT, rec))
        shutil.copyfile(os.path.join(build, "witnesses", b["id"] + ".colormat"), os.path.join(wdir, b["id"] + ".colormat"))
        src = meta[c["cycles"]][8]
        if "SunYLZ2" in src:
            credit = LYZ_CREDIT
        elif "search" in src:
            credit = B.SEARCH_C
        else:
            credit = "built here"
        rows.append(dict(base, label="VERIFIED", witness=f"phase3/witnesses/XII_XIII/{b['id']}.colormat", n=b["n"],
                         sha256=b["sha256"], stored="yes", construction=meta[c["cycles"]][7], source=src,
                         file_credit=credit, checks=CHECKS, check_record=rec, notes=""))
    if len({r["cycles"] for r in rows if r["table"] == "XII"}) != sum(1 for r in rows if r["table"] == "XII"):
        raise SystemExit("STOP: a Table XII cell twice")
    cols = ["table", "cycles", "survey_value", "survey_kind", "survey_ref", "survey_ref_from", "label", "witness", "n",
            "sha256", "stored", "construction", "source", "file_credit", "checks", "check_record", "notes"]
    with open(os.path.join(HERE, "coverage_XII_XIII.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    cnt = Counter((r["table"], r["label"]) for r in rows)
    with open(os.path.join(HERE, "COVERAGE_XII_XIII.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 3 coverage, Tables XII and XIII (9 to 12 December 2026)\n\n")
        f.write("Every cell of the survey's Tables XII and XIII (DS1 rev. 18, pp.61-62) with a lower side, and the three "
                "values printed in Table XII's general-results column. General formulas are not cells. Cells that are "
                "rows elsewhere point there and are not counted twice. The full rows, with sources and pages, are in "
                "`coverage_XII_XIII.csv`.\n\n")
        f.write("| table | label | cells |\n|---|---|---:|\n")
        for (t, lab), v in sorted(cnt.items()):
            f.write(f"| {t} | {lab} | {v} |\n")
        f.write("\n| table | cycles | survey | label | n | witness or note |\n|---|---|---:|---|---:|---|\n")
        for r in rows:
            what = f"`{r['witness']}`" if r["witness"] else r["notes"]
            f.write(f"| {r['table']} | {r['cycles']} | {r['survey_value']} | {r['label']} | {r['n']} | {what} |\n")
    print(cnt)


if __name__ == "__main__":
    main()
