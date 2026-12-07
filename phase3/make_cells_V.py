"""Write phase3/cells_V.csv, the cells of Tables Va and Vb with a lower side, from the transcription of the survey.

usage: python3 phase3/make_cells_V.py

Source: phase3/cells_DS1rev18_tables_III_XIII.csv, the cell-by-cell transcription of Radziszowski, Small Ramsey Numbers,
DS1 revision 18 (24 April 2026), Table Va (p.26) and Table Vb (p.28). Formula entries (Vb, column "Cn (n>=m)") are not
cells. Each row gets:

  survey_value   the exact value, or the lower bound of a range
  witness_n      survey_value - 1, the order of a coloring that shows the lower side
  survey_ref     the survey's reference(s) for the entry's lower side, as below (one exception, C3 K3, noted there)
  survey_ref_from where in the survey that reference is given
  route          how the witness is obtained here

survey_ref, Table Va. Table Va prints no references in its cells; its caption (p.26) says "for other details see [FLPS],
and items 4.1.a/b/c/l/m, 5.1.a". The references are taken from those items:
  two paths          5.1.a (p.34) "R(Pm, Pn) = n + [m/2] - 1 for all n >= m >= 2 [GeGy]"
  a path, a cycle    4.1.l (p.26) "Result obtained by Faudree, Lawrence, Parsons and Schelp in 1974 [FLPS]"
  two cycles         4.1.a (p.25) "R(C3, C3) = 6 [BaLiu, Bush, GG], R(C4, C4) = 6 [ChH1]";
                     4.1.c (p.25) "Result obtained independently in [Ros1] and [FS1]" (all other pairs);
                     4.1.b (p.25) "R(C3, Cn) = 2n - 1 for n >= 4, R(C4, Cn) = n + 1 for n >= 6, R(C5, Cn) = 2n - 1 for
                     n >= 5, and R(C6, C6) = 8 [ChaS]" (added where it applies)
survey_ref, Table Vb. The cell's printed references. 4.2.b (p.28): "For joint credits marked in Table Vb with "-", the
first reference is for the lower bound and the second for the upper bound", so for "-" only the first is kept; "/" joins
references that share the credit, and both are kept. Where the slot is "..." or empty to the right of a "..." in the same row, the value lies in
the range of the general theorem of its row (the formula entry "Cn (n>=m)" for the same Km), and that formula's
reference is used (registration, decision 6; the ranges are listed in 4.2, p.27). The C3 K3 cell prints only "2.1.a";
that item credits [BaLiu] and [Bush] for R(3, 3) <= 6, the upper bound, and they are copied as the cell prints them (the
lower side, R(3, 3) > 5, is the 5-cycle coloring of the classical cell). R(C9, K9)
is marked "conj." (4.2, p.27: conjectured in [FS4, EFRS2]); its lower bound is 5.18.a [ChH2] (p.53).
"""
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "phase3", "cells_DS1rev18_tables_III_XIII.csv")
OUT = os.path.join(ROOT, "phase3", "cells_V.csv")

AUTHORS = {"K7", "K8", "K10", "K11", "K12"}   # C4 cells built from authors' graphs (phase3/scripts/)
CITED = {"K5", "K6", "K9"}                    # C4 cells with no construction or file used here


def va_ref(G, H):
    tg, g, th, h = G[0], int(G[1:]), H[0], int(H[1:])
    if tg == th == "P":
        return "GeGy", "5.1.a, p.34"
    if tg != th:
        return "FLPS", "4.1.l, p.26"
    m, n = min(g, h), max(g, h)
    if (m, n) == (3, 3):
        return "BaLiu;Bush;GG", "4.1.a, p.25"
    if (m, n) == (4, 4):
        return "ChH1", "4.1.a, p.25"
    refs, where = ["Ros1", "FS1"], ["4.1.c"]
    if (m == 3 and n >= 4) or (m == 4 and n >= 6) or (m == 5 and n >= 5) or (m, n) == (6, 6):
        refs.append("ChaS")
        where.append("4.1.b")
    return ";".join(refs), ", ".join(where) + ", p.25"


def main():
    T = list(csv.DictReader(open(SRC, encoding="utf-8")))
    formula = {r["H"]: r["refs"] for r in T if r["table"] == "Vb" and r["kind"] == "formula"}
    out = []
    for r in T:
        t = r["table"]
        if t not in ("Va", "Vb") or r["kind"] == "formula":
            continue
        G, H = r["G"], r["H"]
        value = r["value"] if r["kind"] == "exact" else r["lower"]
        kind = r["kind"]
        if "marked 'conj.'" in r["note"]:
            kind = "conjecture"
        if t == "Va":
            ref, where = va_ref(G, H)
            route = "five_cycle" if (G, H) in (("C3", "C3"), ("C4", "C4")) else "paper_form"
        else:
            printed = r["refs"]
            note = r["note"]
            if kind == "conjecture":
                ref, where = "FS4;EFRS2", "4.2, p.27 (conjecture); lower bound 5.18.a [ChH2], p.53"
            elif printed == "2.1.a":
                ref, where = "BaLiu;Bush", "Table Vb cell \"2.1.a\", p.28; item 2.1.a, p.7 (credited there for R(3,3) <= 6)"
            elif printed and "refs printed as '" in note and "-" in note.split("refs printed as '")[1].split("'")[0]:
                ref, where = printed.split(";")[0], f"Table Vb cell \"{note.split(chr(39))[1]}\", p.28; first reference " \
                                                    "is for the lower bound (4.2.b, p.28)"
            elif printed:
                shown = note.split("'")[1] if "refs printed as '" in note else printed
                ref, where = printed, f"Table Vb cell \"{shown}\", p.28"
            else:
                slot = ("\"...\" slot" if "ref slot shows '...'" in note
                        else "empty reference slot, to the right of a \"...\" slot in the same row")
                ref, where = formula[H], f"Table Vb, {slot}; the reference of the row's formula entry for {H} (4.2, p.27)"
            mlen, nk = int(G[1:]), int(H[1:])
            if G == "C3":
                route = "classical_cell"
            elif G == "C4" and H in AUTHORS:
                route = "authors_graph"
            elif G == "C4" and H in CITED:
                route = "cited"
            else:
                assert (mlen - 1) * (nk - 1) + 1 >= int(value), (G, H)
                route = "ChH2"
        out.append(dict(table=t, G=G, H=H, survey_kind=kind, survey_value=value, witness_n=str(int(value) - 1),
                        survey_ref=ref, survey_ref_from=where, route=route))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator="\r\n")
        w.writeheader()
        w.writerows(out)
    print(len(out), "rows")


if __name__ == "__main__":
    main()
