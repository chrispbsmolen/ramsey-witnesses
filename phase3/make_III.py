"""Write phase3/coverage_III.csv, phase3/COVERAGE_III.md, the stored witnesses and the check records for Tables
IIIa and IIIb from a build of phase3/build_III.py.

Usage: python3 phase3/make_III.py BUILD SRC   (BUILD = the OUT folder of a checked build_III.py run, SRC = its sources)

The construction, source, credit and storage of each row are taken from build_III.py as it is now, rebuilt from SRC,
and each rebuilt witness must be byte for byte the one BUILD checked.

Every cell of Tables IIIa and IIIb with a lower side gets one row. A cell with a witness is VERIFIED when its check
record passes. A cell without one is CITED, with the reason in its notes.
"""
import csv
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATE = "2026-12-07"
TRANSCRIPTION = os.path.join(HERE, "cells_DS1rev18_tables_III_XIII.csv")

# cells with a lower side and no witness here, with what was found
CITED = {
    ("K4", "K6-e"): "no published construction or file of a 29-vertex coloring was found here",
    ("K5", "K4-e"): "no published construction or file of a 15-vertex coloring was found here",
    ("K6", "K4-e"): "no published construction or file of a 20-vertex coloring was found here",
    ("K3", "K15-e"): "MPR (author copy rk3j10.pdf, p.7) says WWY2 contains circulant (15,68)-graphs; no distance set or file of one was found here",
}


def sha_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def survey_cells():
    out = []
    for r in csv.DictReader(open(TRANSCRIPTION, encoding="utf-8")):
        if r["table"] not in ("IIIa", "IIIb"):
            continue
        if r["kind"] == "exact":
            lower = int(r["value"])
        elif r["lower"]:
            lower = int(r["lower"])
        else:
            continue  # only an upper bound is printed
        refs = r["refs"].split(";") if r["refs"] else []
        if r["kind"] == "exact" and not refs:
            ref, ref_from = "3.1.a", "Table IIIa, p.16, no reference printed for the cell; item 3.1.a, p.16"
        else:
            ref = refs[0]
            where = "References for Table IIIa, p.17" if r["table"] == "IIIa" else "Table IIIb, p.17"
            ref_from = f"{where}, the cell's {'lower (top) ' if len(refs) > 1 else ''}reference"
        if (r["G"], r["H"]) == ("K6", "K4-e"):
            ref, ref_from = "ShWR", "References for Table IIIa, p.17, printed 'McN/' over 'ShWR'; registration decision 5"
        out.append(dict(table=r["table"], G=r["G"], H=r["H"], value=lower, kind=r["kind"], ref=ref, ref_from=ref_from))
    return out


def main():
    build, src = sys.argv[1], sys.argv[2]
    built = {(r["G"], r["H"]): r for r in csv.DictReader(open(os.path.join(build, "III_build.csv")))}
    sys.path.insert(0, HERE)
    import build_III
    for m in build_III.build_rows(src):
        b = built[(m["G"], m["H"])]
        text = "\n".join(m["rows"]) + "\n"
        if hashlib.sha256(text.encode()).hexdigest() != b["sha256"]:
            raise SystemExit(f"STOP: rebuilt {b['id']} differs from the checked witness")
        b.update(construction=m["construction"], source=m["source"], file_credit=m["file_credit"],
                 stored=str(m["stored"]))
    wdir = os.path.join(HERE, "witnesses", "III")
    os.makedirs(wdir, exist_ok=True)
    rows = []
    for c in survey_cells():
        key = (c["G"], c["H"])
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
        src = os.path.join(build, "witnesses", b["id"] + ".colormat")
        stored = b["stored"] == "True"
        rec = f"intake/checks/{DATE}_phase3_{b['id']}"
        if not os.path.isdir(os.path.join(ROOT, rec)):
            shutil.copytree(os.path.join(build, "checks", b["id"]), os.path.join(ROOT, rec))
        if stored:
            shutil.copyfile(src, os.path.join(wdir, b["id"] + ".colormat"))
        checks = ("both colors checked by two exact checkers (clique.c and gen0 for K_k and K_k - e, subg.c and VF2 "
                  "for K3 - e), no symmetry reduction; planted copies found in each color where the pattern fits; "
                  "one-vertex-larger controls found a copy")
        if b["extension_notes"]:
            checks += " (" + b["extension_notes"] + ")"
        rows.append(dict(base, label="VERIFIED",
                         witness=f"phase3/witnesses/III/{b['id']}.colormat" if stored else "",
                         n=b["n"], sha256=b["sha256"], stored="yes" if stored else "no",
                         construction=b["construction"], source=b["source"], file_credit=b["file_credit"],
                         checks=checks, check_record=rec,
                         notes="" if stored else "not stored (registration rule 4); phase3/fetch_III.sh and "
                                                 "phase3/build_III.py rebuild it, and its SHA-256 is given"))
    cols = ["table", "G", "H", "survey_value", "survey_kind", "survey_ref", "survey_ref_from", "label", "witness", "n",
            "sha256", "stored", "construction", "source", "file_credit", "checks", "check_record", "notes"]
    with open(os.path.join(HERE, "coverage_III.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    cnt = Counter((r["table"], r["label"]) for r in rows)
    with open(os.path.join(HERE, "COVERAGE_III.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 3 coverage, Tables IIIa and IIIb (7 December 2026)\n\n")
        f.write("Every cell of the survey's Tables IIIa and IIIb (DS1 rev. 18, Table IIIa on p.16, its references and "
                "Table IIIb on p.17) with a lower side. The full rows, "
                "with sources and pages, are in `coverage_III.csv`.\n\n")
        f.write("| table | label | cells |\n|---|---|---:|\n")
        for (t, l), v in sorted(cnt.items()):
            f.write(f"| {t} | {l} | {v} |\n")
        f.write("\n| table | G | H | survey | label | n | witness or reason |\n|---|---|---|---:|---|---:|---|\n")
        for r in rows:
            what = r["witness"] and f"`{r['witness']}`" or (r["sha256"] and f"not stored, SHA-256 {r['sha256'][:16]}..."
                                                            or r["notes"])
            f.write(f"| {r['table']} | {r['G']} | {r['H']} | {r['survey_value']} | {r['label']} | {r['n']} | {what} |\n")
    print(cnt)


if __name__ == "__main__":
    main()
