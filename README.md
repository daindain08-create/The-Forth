# The cost of joining Hamming repairs of directed walks

[![Finite checks](https://github.com/daindain08-create/The-Forth/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/daindain08-create/The-Forth/actions/workflows/verify.yml) [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25440777.svg)](https://doi.org/10.5281/zenodo.25440777)

[dinastand](https://orcid.org/0009-0008-5871-5451) · IHATOV RESEARCH LAB · [Research page / 論文・日本語資料](https://ihatov-research-lab.skillfulpecan32.chatgpt.site/publications/the-forth/)

How much can a cut reduce the cost of repairing a directed walk? Inspect the example 302313023 and replay four suites.

有向ウォークを途中で分けたときの修復費用を調べます。例の列を4文字目または5文字目で切ると費用が4減ります。[手順](replication/START_JA.txt) から各検算をたどれます。

## Reproduce / 再現手順

Linux · Python 3.10+ · GNU C++17 · OpenMP. Keep Python assertions enabled. Run from the repository root.

    cd replication
    sha256sum -c SHA256SUMS.txt
    python3 -B cuts.py 302313023
    python3 -B verification/replay.py

[Scope and original instructions](replication/README.md) · [Archive](The_Forth_Verification.zip) · [SHA-256](ARCHIVE.sha256)

The checks reproduce finite computations. General claims depend on the arguments in the paper. 有限範囲の検算です。一般の場合の証明は論文を参照してください。

## Citation and reuse / 引用と利用条件

dinastand (2026). *The cost of joining Hamming repairs of directed walks*. R1, Zenodo. https://doi.org/10.5281/zenodo.25440777

[MIT](replication/LICENSE-MIT.txt) for verification code · [CC BY 4.0](replication/LICENSE.txt) for documentation and reference data. See the original notices for scope.
