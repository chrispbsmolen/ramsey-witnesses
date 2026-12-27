"""Cells that a table of the survey prints with an upper bound only, and that table/cells.csv holds (with no survey
lower bound, so with no label in its column survey_tables). site/make_data.py and site/make_history.py show each under
the table that prints it. Read in DS1 rev. 18 (PDF SHA-256 9519a676...91bc):
- R(6,14): Table Ia p.6, row 6, column 14: no lower bound, upper bound 5033 [HW+].
- R(K10,K5-e): Table IIIa p.16, row K10, column K5-e: no lower bound, upper bound 233 [BZ3].
"""
UPPER_ONLY = {'6,14': 'Ia', 'K10,K5-e': 'IIIa'}
