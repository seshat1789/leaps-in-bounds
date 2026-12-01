# Witness for 8,176,554 nine-line types

The official Leaps in Bounds affine-line checker read 8,253,067 integer arrangements and found **8,176,554 distinct types**. The first 3,111,341 are in general position. The added 5,065,213 types have parallel lines. OpenAI Codex with GPT-6.2 Astra researchers developed the additional witnesses and checked their counts.

The generator uses the existing complete general-position search from [PR #171](https://github.com/daniel-munro/leaps-in-bounds/pull/171). To construct the additional arrangements, start with a labelled integer realization of each of the 4,381 realizable nine-point projective types in general position. The coordinates were reconstructed from the signed determinants in the [Fukuda–Miyata–Moriyama catalogue](https://arxiv.org/abs/1204.0645). The 36 lines through pairs subdivide the projective plane. Place the distinguished point at infinity on an open edge or an intersection other than an original point, then dualize. The two sets have 3,485,154 and 1,580,059 marking orbits. This separate symmetry calculation agrees with the canonical forms computed from the nine-line equations.

## Reproduction

Use the certificate generator `affine-line-arrangements-9-lower-8176554.py` from its submission and the [pinned upstream checker](https://github.com/daniel-munro/leaps-in-bounds/blob/c200214d6a3450ea15ed583570a0fff9b4195e37/scripts/certificates/families/line_arrangement.py). Install the upstream Python requirements. On Linux or macOS, capture the generator's binary stdout in a file and run the checker. The second command takes the path to the source directory of the pinned upstream revision.

    PYTHONHASHSEED=0 python affine-line-arrangements-9-lower-8176554.py > witness.txt
    python check.py /path/to/leaps-in-bounds witness.txt

On Windows, use a Python binary file handle for stdout to preserve the LF stream. The file has 770,147,225 bytes and SHA-256 `d5e55545be0c35a2ca648f4211aac6912e043d1eee39181b7dcc8f9a47976408`. The normal generator took 4,115 seconds of wall time while sharing the computer with other calculations. A separate four-worker Windows replay took 5,121.5 seconds and observed every canonical digest produced by the official family. A separately built input using the archived general-position output had exactly the same bytes as the standalone generator. The reference counts and hashes are in `normal.json`, `official.json` and `marking-count.json`.
