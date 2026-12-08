"""Write phase3/coverage_IV.csv, phase3/COVERAGE_IV.md, the stored witnesses and the check records for Tables
IVa, IVb and IVc from a build of phase3/build_IV.py.

Usage: python3 phase3/make_IV.py BUILD SRC   (BUILD = the OUT folder of a checked build_IV.py run, SRC = its sources)

The construction, source, credit and storage of each row are taken from build_IV.py as it is now, rebuilt from SRC,
and each rebuilt witness must be byte for byte the one BUILD checked.

Every cell of Tables IVa, IVb and IVc with a lower side gets one row. A cell with a witness is VERIFIED when its
check record passes. A cell without one is CITED, with the reason in its notes.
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

# cells with a lower side and no witness here, with what was found
NOT_FOUND = "no published construction or file of a {n}-vertex coloring was found here, and the computer search " \
            "(phase3/search_IV) found none"
CITED = {
    ("IVa", "C4", "K1,41"): NOT_FOUND.format(n=48),
    ("IVc", "K2,10", "K2,4"): NOT_FOUND.format(n=23),
    ("IVc", "K2,11", "K2,5"): "the Van Overberghe file K(2,11)K(2,5)n27.g6 at f972741 is empty; " + NOT_FOUND.format(n=27),
}
PAGES = {"IVa": "Table IVa, p.21", "IVb": "Table IVb, p.22", "IVc": "Table IVc, p.22"}


def sha_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def survey_cells():
    out = []
    for r in csv.DictReader(open(TRANSCRIPTION, encoding="utf-8")):
        if r["table"] not in ("IVa", "IVb", "IVc"):
            continue
        if r["kind"] == "exact":
            lower = int(r["value"])
        elif r["lower"]:
            lower = int(r["lower"])
        else:
            continue  # only an upper bound is printed
        m = re.search(r"refs printed as '([^']+)'", r["note"])
        ref = m.group(1) if m else r["refs"].replace(";", "/")
        how = "the cell's reference as printed" + (" (lower-upper)" if "-" in ref else "")
        note = "the survey marks this value with an asterisk, an unpublished result" if "asterisk" in r["note"] else ""
        out.append(dict(table=r["table"], G=r["G"], H=r["H"], value=lower, kind=r["kind"], ref=ref,
                        ref_from=f"{PAGES[r['table']]}, {how}", note=note))
    return out


def main():
    build, src = sys.argv[1], sys.argv[2]
    built = {(r["table"], r["G"], r["H"]): r for r in csv.DictReader(open(os.path.join(build, "IV_build.csv")))}
    sys.path.insert(0, HERE)
    import build_IV
    for m in build_IV.build_rows(src):
        b = built[(m["table"], m["G"], m["H"])]
        text = "\n".join(m["rows"]) + "\n"
        if hashlib.sha256(text.encode()).hexdigest() != b["sha256"]:
            raise SystemExit(f"STOP: rebuilt {b['id']} differs from the checked witness")
        b.update(construction=m["construction"], source=m["source"], file_credit=m["file_credit"],
                 stored=str(m["stored"]))
    wdir = os.path.join(HERE, "witnesses", "IV")
    os.makedirs(wdir, exist_ok=True)
    rows = []
    for c in survey_cells():
        key = (c["table"], c["G"], c["H"])
        b = built.get(key)
        base = dict(table=c["table"], G=c["G"], H=c["H"], survey_value=c["value"], survey_kind=c["kind"],
                    survey_ref=c["ref"], survey_ref_from=c["ref_from"])
        if b is None:
            if key not in CITED:
                raise SystemExit(f"STOP: no witness and no reason for {key}")
            rows.append(dict(base, label="CITED", witness="", n="", sha256="", stored="", construction="",
                             source="", file_credit="", checks="", check_record="", notes="; ".join(x for x in (c["note"], CITED[key]) if x)))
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
        checks = ("both colors checked by two exact checkers (kst.c and kst_count.py for K_s,t, subg.c and VF2 for C4 = K2,2), "
                  "no symmetry reduction; planted copies found in each color where the pattern fits; one-vertex-larger "
                  "controls found a copy")
        if b["extension_notes"]:
            checks += " (" + b["extension_notes"] + ")"
        rows.append(dict(base, label="VERIFIED",
                         witness=f"phase3/witnesses/IV/{b['id']}.colormat" if stored else "",
                         n=b["n"], sha256=b["sha256"], stored="yes" if stored else "no",
                         construction=b["construction"], source=b["source"], file_credit=b["file_credit"],
                         checks=checks, check_record=rec,
                         notes=c["note"] if stored else "; ".join(x for x in (c["note"],
                             "not stored (registration rule 4, no license); its file is a House of Graphs graph6 download "
                             "made by hand (the site disallows automated fetching), which phase3/fetch_IV.sh copies from "
                             "the folder given to it; phase3/build_IV.py checks the file against the SHA-256 it pins and "
                             "rebuilds the witness, whose SHA-256 is given") if x)))
    cols = ["table", "G", "H", "survey_value", "survey_kind", "survey_ref", "survey_ref_from", "label", "witness", "n",
            "sha256", "stored", "construction", "source", "file_credit", "checks", "check_record", "notes"]
    with open(os.path.join(HERE, "coverage_IV.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    cnt = Counter((r["table"], r["label"]) for r in rows)
    with open(os.path.join(HERE, "COVERAGE_IV.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 3 coverage, Tables IVa, IVb and IVc (8 December 2026)\n\n")
        f.write("Every cell of the survey's Tables IVa, IVb and IVc (DS1 rev. 18, Table IVa on p.21, Tables IVb and "
                "IVc on p.22) with a lower side. The full rows, with sources and pages, are in `coverage_IV.csv`.\n\n")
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
