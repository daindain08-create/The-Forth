# Reproducibility supplement · The Forth R1

Use Linux with Python 3.10 or later, GNU C++17 (g++), and OpenMP. Leave Python assertions enabled. The programs need no network connection. They build in temporary directories, and the unreduced order-four comparison alone creates a temporary table of about 34 MB. From this directory run

    python3 -B replay.py

The command checks MANIFEST.sha256 before and after execution. The four suites use private working copies. The final cross-check reads the printed examples and reference tables and independently checks small instances. A successful run ends with “PASS all four R1 suites and manuscript checks”. For a quick test run only

    python3 -B manuscript_checks.py

## What the four suites count

* **maximum/** contains the original computations for the maximum and the finite-value criterion. Its local README retains the earlier numbering. In R1 use Theorem A, the theorem on cyclic endpoints in Section 3, and the exact-length obstruction in Section 2. The order-four counts concern labelled pairs. The order-five screen enumerates repair graphs, then tests extra input arcs on selected candidates. The shortest-word table fixes a pair at each order.
* **second/** checks 114 constructed examples, a six-vertex screen, 419 cases in a restricted girth search and 15 selected instances by profile closure. Its reference log includes SHA-256 digests of four tables. The oriented-graph screen concerns a restricted family of repair graphs.
* **even/** checks the four equality classes for the second value. The 45 rows in tested_pairs6.csv survive a necessary-condition screen targeting M at least 12. The value 11 need not be present. The stress table counts generated objects with a marked cycle. It is not an enumeration of all isomorphism classes.
* **third/** compares two repair graphs with the same input graph. Its full.csv concerns exactly four instances, at orders six and eight. Its witness.csv checks the specified words for 30 even orders.
* **manuscript_checks.py** compares the nine-symbol opening and the final five cuts by direct comparison with legal words. It also checks the seven-symbol endpoint example, summary numbers, local arc lists and selected Boolean rows through order 64. It uses no code from any of the other four suites.

The calculations are finite checks. The main theorems use proofs for arbitrary order. No search cutoff certifies divergence. A verified hash indicates agreement with the supplied bytes only.
