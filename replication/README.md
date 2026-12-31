# The Forth · Reproduction files

**The cost of joining Hamming repairs of directed walks**  
dinastand · 20 December 2026

Unzip and run from this directory. All computations run locally.

- Run python3 cuts.py 302313023 to print CSV for every nonempty cut of the opening word on the fixed four-vertex pair. The cut after 5 symbols costs 1 on the left and 0 on the right, against 5 for the whole word. Cuts 4 and 5 both save 4. This additional example program is separate from the original four suites.
- Run python3 -B verification/manuscript_checks.py for selected manuscript checks. Both commands require Python 3.10 or later and only the standard library.
- Run python3 -B verification/replay.py on Linux with Python 3.10+, GNU C++17 and OpenMP to reproduce all four suites. Keep Python assertions enabled. See verification/README.md for scope and replay.log for a reference run.
- Run sha256sum -c SHA256SUMS.txt on Linux to check file integrity.

The original R1 reference data and verification code are unchanged. The order-four second value in Appendix A uses enumeration. General statements in the paper rely on the mathematical arguments.
