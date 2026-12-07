"""Assemble the phase 3 records for Tables Va and Vb from a build folder.

usage: python3 phase3/make_phase3.py BUILD phase3/cells_V.csv
BUILD holds Va/ and Vb/ as written by phase3/build_V.py and phase3/build_Vb.py, and Vb_c4/ (witnesses/ and checks/)
for the C4 rows built from authors' graphs (phase3/scripts/). phase3/cells_V.csv lists the cells of Tables Va and Vb.

Writes phase3/witnesses/Va/, phase3/witnesses/Vb/, intake/checks/2026-12-06_phase3_<id>/ (checks.jsonl and SHA256SUMS),
phase3/coverage.csv (CRLF) and phase3/COVERAGE.md.
"""
import csv
import glob
import hashlib
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_V import paper_form  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD, INV = sys.argv[1], sys.argv[2]
DATE = "2026-12-06"

SRC = {
    "GeGy": ("Gerencser and Gyarfas, On Ramsey-type problems, Ann. Univ. Sci. Budapest. Eotvos Sect. Math. 10 (1967) "
             "167-170, p.169 (a): \"Let G consist of the disjoint graphs H1, H2 with k and [(l+1)/2]-1 points "
             "respectively, where the graph H1 is complete.\" H2 is taken complete here. Read from the author copy at "
             "https://www.renyi.hu/~gyarfas/Cikkek/01_GerencserGyarfas_OnRamseyTypeProblems.pdf"),
    "FLPS1": ("Faudree, Lawrence, Parsons and Schelp, Path-cycle Ramsey numbers, Discrete Math. 10 (1974) 269-277, p.273, Theorem 1 (R(P_r, C_s), s odd, r >= s >= 3): \"The graph K_{r-1} u K_{r-1} contains no "
              "P_r and its complement contains no C_s\""),
    "FLPS2": ("Faudree, Lawrence, Parsons and Schelp, Path-cycle Ramsey numbers, Discrete Math. 10 (1974) 269-277, p.274, Theorem 2 (R(P_r, C_s), s even, r >= s >= 4): \"The graph K_{r-1} u K_{(s/2)-1} contains no "
              "P_r and its complement contains no C_s\""),
    "FLPS3": ("Faudree, Lawrence, Parsons and Schelp, Path-cycle Ramsey numbers, Discrete Math. 10 (1974) 269-277, p.274, Theorem 3 (R(C_r, P_s), r even, r >= s >= 2): \"The graph K_{r-1} u K_{[s/2]-1} shows "
              "R(C_r, P_s) > r + [s/2] - 2\""),
    "FLPS4": ("Faudree, Lawrence, Parsons and Schelp, Path-cycle Ramsey numbers, Discrete Math. 10 (1974) 269-277, p.275, Theorem 4 (R(C_r, P_s), r odd, r >= s >= 2): \"The graphs Ḡ = K_{s-1} u K_{s-1} and "
              "G = K_{r-1} u K_{[s/2]-1} show\" the lower bound; the witness is the one of the two with the larger order "
              "(where they tie, K_{s-1} u K_{s-1})"),
    "FS1c1": ("Faudree and Schelp, All Ramsey numbers for cycles in graphs, Discrete Math. 8 (1974) 313-329, p.320, Corollary 1 (c(m, r), 3 <= r <= m, m > 3, r odd): \"Since K_{m-1} u K_{m-1} contains no "
              "cycle of length m and its complement contains no cycles of odd length\""),
    "FS1c3": ("Faudree and Schelp, All Ramsey numbers for cycles in graphs, Discrete Math. 8 (1974) 313-329, p.328, Corollary 3 (c(2m, 2r), 2m >= 2r >= 6): \"Since K_{2m-1} u K_{r-1} contains no cycle of "
              "length 2m and its complement contains no cycle of length 2r\""),
    "FS1c4a": ("Faudree and Schelp, All Ramsey numbers for cycles in graphs, Discrete Math. 8 (1974) 313-329, p.329, Corollary 4 (c(2m + 1, 2r), r >= 3): \"For 2m + 1 >= 3r, K_{2m} u K_{r-1} is a graph "
               "which implies that c(2m + 1, 2r) > 2m + r - 1\""),
    "FS1c4b": ("Faudree and Schelp, All Ramsey numbers for cycles in graphs, Discrete Math. 8 (1974) 313-329, p.329, Corollary 4 (c(2m + 1, 2r), r >= 3): \"Also K_{2r-1} u K_{2r-1} contains no cycle of "
               "length 2r and its complement contains no cycle of odd length, so c(2m + 1, 2r) > 4r - 2 for "
               "2r <= 2m + 1 <= 3r - 1\""),
    "ChaS": ("Chartrand and Schuster, On the existence of specified cycles in complementary graphs, Bull. Amer. Math. "
             "Soc. 77 (1971) 995-998, p.996, Theorem 2 (c(4, n), which they define with G containing C_4 or Ḡ containing "
             "C_n): \"For H = K(1, n) and H̄ = k_1 u K_n, we observe that H has no cycles and H̄ no (n+1)-cycles so "
             "that c(4, n+1) >= n+2\" (k_1, as printed, is the single vertex K_1)"),
    "ChH2": ("Chvatal and Harary, Generalized Ramsey theory for graphs III, Pacific J. Math. 41 (1972) 335-345, p.338, "
             "Lemma 4: r(F1,F2) >= (c-1)(chi-1)+1, shown by G = (chi-1)K_(c-1): \"Since G has no component with at "
             "least c points, it cannot possibly contain F1. On the other hand, the complement \u1e20 is "
             "(chi-1)-chromatic and hence cannot contain the chi-chromatic graph F2.\" (survey item 5.18.a)"),
}
CHECKS_BASE = ("both checkers on every color of the whole coloring, no symmetry reduction: subg.c and networkx VF2 for "
               "a pattern that is not complete, clique.c and gen0 for a complete graph (C3 is K3); ")


def checks_text(planted, patterns, n):
    """Describe the controls of one record exactly: a planted copy where the pattern fits, else why not."""
    if planted == {0, 1}:
        mid = "a copy planted in each color is found by both"
    else:
        parts = [f"a copy planted in color {c} is found by both" for c in sorted(planted)]
        for c in (0, 1):
            if c not in planted:
                parts.append(f"color {c}'s pattern {patterns[c]} has more than {n} vertices, so no copy can be planted "
                             f"(or exist) there")
        mid = "; ".join(parts)
    return CHECKS_BASE + mid + "; one-vertex-larger controls as in the record"


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def record_dir(cid):
    return os.path.join(ROOT, "intake", "checks", f"{DATE}_phase3_{cid}")


def copy_checks(src_dir, cid, witness_path, stored):
    d = record_dir(cid)
    os.makedirs(d, exist_ok=True)
    shutil.copy(os.path.join(src_dir, "checks.jsonl"), os.path.join(d, "checks.jsonl"))
    lines = [f"{sha(os.path.join(d, 'checks.jsonl'))}  checks.jsonl"]
    lines.append(f"{sha(witness_path)}  {os.path.basename(witness_path)}" + ("" if stored else "  (not stored)"))
    with open(os.path.join(d, "SHA256SUMS"), "w") as f:
        f.write("\n".join(lines) + "\n")
    L = [json.loads(l) for l in open(os.path.join(d, "checks.jsonl"))]
    summ = [x for x in L if x["check"] == "summary"]
    ext = [x for x in L if x["check"] == "control_extension"]
    inp = [x for x in L if x["check"] == "input"][0]
    planted = {x["color"] for x in L if x["check"] == "control_planted" and x["result"] == "PASS"}
    return summ[-1]["result"], len(ext), checks_text(planted, inp["patterns"], inp["n"])


def main():
    inv = [r for r in csv.DictReader(open(INV)) if r["table"] in ("Va", "Vb")]
    cells = {r["cell"]: r for r in csv.DictReader(open(os.path.join(ROOT, "table", "cells.csv")))}
    built = {}
    for f in glob.glob(os.path.join(BUILD, "Va", "Va_build*.csv")) + glob.glob(os.path.join(BUILD, "Vb", "Vb_build*.csv")):
        for r in csv.DictReader(open(f)):
            built[(r["G"], r["H"])] = r
    out = []
    for t in ("Va", "Vb"):
        os.makedirs(os.path.join(ROOT, "phase3", "witnesses", t), exist_ok=True)
    for r in inv:
        t, G, H = r["table"], r["G"], r["H"]
        row = dict(table=t, G=G, H=H, survey_value=r["survey_value"], survey_kind=r["survey_kind"], survey_ref=r["survey_ref"],
                   survey_ref_from=r["survey_ref_from"],
                   label="", witness="", n="", sha256="", stored="", construction="", source="", file_credit="",
                   checks="", check_record="", notes="")
        b = built.get((G, H))
        if t == "Vb" and G == "C3":
            k = H[1:]
            c = cells.get(f"3,{k}")
            row.update(label="SAME AS CLASSICAL CELL", notes=f"R(C3,K{k}) = R(3,{k}); see table/cells.csv row \"3,{k}\" "
                       f"({c['status_now'] if c else 'row not found'}; witness {c['best_witness'] if c else ''})")
        elif b is not None and b.get("check", b.get("result")) == "PASS":
            cid = b["id"]
            src_w = os.path.join(BUILD, t, "witnesses", cid + ".colormat")
            dst_w = os.path.join(ROOT, "phase3", "witnesses", t, cid + ".colormat")
            shutil.copy(src_w, dst_w)
            res, next_, ctext = copy_checks(os.path.join(BUILD, t, "checks", cid), cid, dst_w, True)
            pf = paper_form(G, H)[0] if t == "Va" else None
            src_key = "ChH2" if t == "Vb" else pf[3]
            how = b["construction"]
            if t == "Va" and pf[0] != "C5":
                assert b["construction"] == f"TWO_CLIQUES K{pf[0]} u K{pf[1]} in color {pf[2]}", (G, H, b["construction"])
            if how == "C5":
                how = "C5 in color 0 and its complement C5 in color 1"
                source = f"the standard 5-cycle coloring; the survey's references for this cell ({r['survey_ref']}) were not read here"
            else:
                source = SRC.get(src_key, "")
            label = "VERIFIED" if res == "PASS" else "FAIL"
            notes = pf[4] if pf else ""
            if r["survey_kind"] == "conjecture":
                # registration, label decision 1: a CONJECTURE row for the value and a separate lower-bound row
                out.append(dict(row, label="CONJECTURE", survey_kind="conjecture", survey_ref_from="4.2, p.27",
                                notes="the survey marks R(C9,K9) = 65 as conjectured (section 4.2); not counted as a proven value"))
                row["survey_ref"] = "ChH2"
                row["survey_ref_from"] = "5.18.a, p.53"
                row["survey_kind"] = "lower bound"
                notes = "lower-bound row for the conjectured value: R(C9,K9) >= 65 by 5.18.a [ChH2]"
            if (G, H) == ("C8", "K9"):
                notes = ("the witness for the printed value 56 is the first 55 vertices of the lemma's coloring "
                         "(seven disjoint K7 and one K6 in color 0)")
            if next_ == 0:
                notes = (notes + "; " if notes else "") + "no one-vertex-larger control (see phase3/README.md)"
            row.update(label=label, witness=os.path.relpath(dst_w, ROOT), n=b["n"], sha256=sha(dst_w), stored="yes",
                       construction=how, source=source, file_credit="built here (MIT, this repository)",
                       checks=ctext, check_record=os.path.relpath(record_dir(cid), ROOT), notes=notes)
        out.append(row)
    # the C4 rows of Table Vb built from authors' graphs
    C4 = {
        "K7": ("Vb_C4_K7_n21_RaT", False,
               "the (C4,K7;21,45)-graph G printed as Figure 1, p.9, of Radziszowski and Tse, A computational approach for "
               "the Ramsey numbers R(C4,K_n), JCMCC 42 (2002) 195-207, read from the page image of the author copy "
               "https://www.cs.rit.edu/~spr/PUBL/paper42.pdf (phase3/scripts/read_matrix_image.py, rat_to_colormat.py)",
               "Radziszowski and Tse; read from the printed matrix of the author copy, which states no license, so the "
               "file is not stored here"),
        "K8": ("Vb_C4_K8_n25_RaT", False,
               "the (C4,K8;25,60)-graph H printed as Figure 2, p.10, of the same paper, read the same way",
               "Radziszowski and Tse; read from the printed matrix of the author copy, which states no license, so the "
               "file is not stored here"),
        "K10": ("Vb_C4_K10_n35_H1_LaLR", False,
                "the graph H1 of Livinsky, Lange and Radziszowski, Computation of the Ramsey numbers R(C4,K9) and "
                "R(C4,K10), arXiv:1310.3017, Figure 3 (adjacency matrix), read from the arXiv source file liv_adj.tex "
                "(phase3/scripts/extract_lalr_h1.py)",
                "Livinsky, Lange and Radziszowski; read from their arXiv source file, which arXiv holds under its "
                "non-exclusive license to distribute only, so the file is not stored here"),
        "K11": ("Vb_C4_K11_n39_VO_HoG44167", False,
                "House of Graphs graph 44167, \"R-K11-C4-39\", uploaded by Steven Van Overberghe with the "
                "comment \"Ramsey-(K11,C4;39)-graph. Vertex-transitive.\", https://houseofgraphs.org/graphs/44167 "
                "(phase3/scripts/hog_to_colormat.py)",
                "Steven Van Overberghe (the survey's reference VO); no license stated, so the file is not stored here"),
        "K12": ("Vb_C4_K12_n42_BoRa_from_HoG44167", False,
                "Boza and Radziszowski, arXiv:2311.13582, Table 1, footnote (p.9): \"Lower bound 43 in case #2 is easily "
                "obtained by adding vertex-disjoint K3 to the lower bound witness graph in case #1\", applied to House of "
                "Graphs graph 44167 (phase3/scripts/hog_to_colormat.py)",
                "built here from Van Overberghe's graph, which has no stated license, so the file is not stored here"),
    }
    for row in out:
        if row["table"] != "Vb" or row["G"] != "C4":
            continue
        k = row["H"]
        if k in C4:
            cid, stored, how, credit = C4[k]
            src_w = os.path.join(BUILD, "Vb_c4", "witnesses", cid + ".colormat")
            if stored:
                dst_w = os.path.join(ROOT, "phase3", "witnesses", "Vb", cid + ".colormat")
                shutil.copy(src_w, dst_w)
                wpath = os.path.relpath(dst_w, ROOT)
            else:
                dst_w = src_w
                wpath = {"K7": "not stored (no license stated); rebuild with phase3/scripts/read_matrix_image.py and "
                               "rat_to_colormat.py",
                         "K8": "not stored (no license stated); rebuild with phase3/scripts/read_matrix_image.py and "
                               "rat_to_colormat.py",
                         "K10": "not stored (arXiv's license to distribute only); rebuild with "
                                "phase3/scripts/extract_lalr_h1.py"}.get(
                    k, "not stored (no license stated); rebuild with phase3/scripts/hog_to_colormat.py")
            res, next_, ctext = copy_checks(os.path.join(BUILD, "Vb_c4", "checks", cid), cid, dst_w, stored)
            n = sum(1 for _ in open(src_w))
            row.update(label="VERIFIED" if res == "PASS" else "FAIL", witness=wpath, n=str(n), sha256=sha(src_w),
                       stored="yes" if stored else "no", construction=how, source=how.split(" (phase3/")[0],
                       file_credit=credit, checks=ctext, check_record=os.path.relpath(record_dir(cid), ROOT))
        elif row["label"] == "":
            why = {"K5": "Clancy, J. Graph Theory 1 (1977) 89-91: not read here",
                   "K6": "Exoo [Ex2]: not read here",
                   "K9": "Radziszowski and Tse, JCMCC 42 (2002), p.9, on their (C4,K9;29)-graphs: \"We don't present these "
                         "graphs\""}.get(k, "")
            row.update(label="CITED", notes=why)
    for row in out:
        if row["label"] == "":
            row.update(label="CITED", notes="no witness built yet")
    cols = list(out[0].keys())
    with open(os.path.join(ROOT, "phase3", "coverage.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\r\n")
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    cnt = Counter((r["table"], r["label"].split(" (")[0]) for r in out)
    md = ["# Phase 3 coverage: Tables Va and Vb (6 December 2026)", "",
          "One row per cell of Tables Va and Vb of the survey (DS1 revision 18) that has a lower side. The full rows,",
          "with the construction, its source and page, the file's credit and the check record, are in `phase3/coverage.csv`.",
          "", "| table | VERIFIED | SAME AS CLASSICAL CELL | CITED | CONJECTURE |", "|---|---|---|---|---|"]
    for t in ("Va", "Vb"):
        md.append(f"| {t} | {cnt[(t, 'VERIFIED')]} | {cnt[(t, 'SAME AS CLASSICAL CELL')]} | {cnt[(t, 'CITED')]} | "
                  f"{cnt[(t, 'CONJECTURE')]} |")
    md += ["", "| table | G | H | survey | label | n | witness |", "|---|---|---|---|---|---|---|"]
    for r in out:
        md.append(f"| {r['table']} | {r['G']} | {r['H']} | {r['survey_value']} | {r['label']} | {r['n']} | "
                  f"{('`' + r['witness'] + '`') if r['stored'] == 'yes' else (r['witness'] or r['notes'])} |")
    open(os.path.join(ROOT, "phase3", "COVERAGE.md"), "w").write("\n".join(md) + "\n")
    print(cnt)


if __name__ == "__main__":
    main()
