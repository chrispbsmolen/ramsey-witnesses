# How R3_3_3_7_n258 was built

Construction: Robertson, Electron. J. Combin. 6 (1999) #R3, Part Two pp.4-5 (survey item 6.2.h): from a (3,3,k;m) coloring, a (3,3,3,k) coloring on 3m + k - 1 vertices.

Input: Geoffrey Exoo's (3,3,7;84) coloring, phase2/witnesses/R3_3_7_n84.colormat.gz in this repository (sent by him
on 16 November 2026, credited to him). Uncompressed SHA-256 of the input as sent (file r337.84):
9a5768ff02dae05903d46ff6de8f87b498613929d277f2233e6c33f6e3513e7a.

Built twice on 29 November 2026, with the two scripts here:
- build_3337.py, using robertson() of constructions.py
- robertson_indep.py, written separately from the text of the paper

Both gave 258 vertices and byte-identical output, uncompressed SHA-256
239aad72429169ee709dc181ecfcd50f8482a2c458ead814d4d7522c94a1845f.

Colors in the output: 0, 1 and 2 have no triangle, 3 has no K7. So R(3,3,3,7) >= 259. The survey's text gives
247 <= R(3,3,3,7) as an example of a bound implied by 6.2.h. With R(3,3,7) >= 85 [Ex18] from its Table XIb, the
same item gives 3 x 85 + 7 - 3 = 259, the bound this file shows.
