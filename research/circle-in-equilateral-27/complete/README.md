# A Lean proof for 27 disks in an equilateral triangle

**The minimum side length is $12+2\sqrt3$** for 27 closed unit disks
with pairwise disjoint interiors. Arbitrary real centers are allowed.
An arrangement attaining the bound comes from removing a disk from
the seven-row triangular array of 28. The difficult part is ruling out
every improvement, including arrangements unrelated to this array.

The two statements use the [Leaps in Bounds definitions](https://github.com/daniel-munro/leaps-in-bounds/blob/23affb42e8931919f3fd8fb55c8f5c6eae10157e/formal/LeapsInBounds/Statements/CircleInTriangle.lean) directly.

| Theorem | Meaning |
| --- | --- |
| [`K27.lower_twenty_seven`](Conclusion.lean) | Every admissible side length is at least $12+2\sqrt3$. |
| [`Disk27.upper_twenty_seven`](DiskCertificates.lean) | There is an admissible configuration at that side length. |

See the [mathematical explanation](PROOF.md) and [verification record](receipt.json).
This is the 27-disk case of the Erdős–Oler conjecture. The argument
does not determine every configuration at equality. The general
conjecture and questions of historical priority are outside the claim.

## Independent replay

Use the [upstream source at 23affb4](https://github.com/daniel-munro/leaps-in-bounds/tree/23affb42e8931919f3fd8fb55c8f5c6eae10157e),
Lean 4.36.0 and the project's pinned mathlib. Python 3.10 or later
with the standard library and XZ support is sufficient. Keep all
files of this directory together. The generator normalizes CRLF line
endings in the copied Lean sources to LF. The scripts need no network access once you have
the inputs and upstream dependencies.

1. Download the [27-disk certificate](https://github.com/seshat1789/leaps-in-bounds/releases/download/triangle-27-v1/triangle-27-certificate.zip).
   Its archive SHA-256 is
   `793179422597dfdbbc6c1ef405d5a315a5eb48db250c360a8412179422555d90`.
   Extract it into an input directory. The generator reads only the
   eight compressed data files numbered 01 through 08. Keep them compressed.
2. Run the following in the upstream `formal` directory. Replace
   `PROOF` by the absolute path of this directory, `INPUT` by the
   directory containing the eight files, and `BUILD` by an empty
   directory outside the upstream checkout. Quote paths containing spaces.
   The first line builds the project's existing geometry prerequisites.

```text
lake build LeapsInBounds.Proofs.CircleInTriangleBasic
python PROOF/generate.py INPUT BUILD
lake env python PROOF/replay.py BUILD ../scripts/check_lean.lean
```

3. The generator checks the eight input hashes, reconstructs the
   arithmetic and coverage programs and compares 174 file hashes with
   [digests.json](digests.json). The replay driver compiles the 73
   [modules in dependency order](order.txt), one at a time with
   `lean -j1`. It then builds the unchanged upstream checker with `lean -c`
   and `leanc` and runs it against [expected.json](expected.json).
   A successful checker returns the empty JSON object `{}`. Its process
   exit code alone is insufficient.

For a quick input and dependency-order check, add `--check-inputs` to
the last command. This step does not verify the mathematics. To resume
an interrupted compilation with unchanged dependencies, append
`--resume-at Block017` or the name of the first incomplete module.
To repeat just the final kernel replay on the same completed build,
append `--replay-only`. The recorded verification used the standalone
checker built locally from the pinned upstream source. The optional
`--interpret-checker` uses `lean --run` and requires more memory.
Earlier attempts with the interpreter and the standalone build stopped
at a local memory limit before giving a verdict. The [receipt](receipt.json) identifies the successful
run separately.

### Resources

On the review machine, the sum of the individual module build times was 69
minutes. The separate kernel replay took 42 minutes. Peak sampled private
memory was 7.6 GiB for a compilation and 11 GiB for the checker.
These are local measurements, with other work on the same machine.
Allow at least 8 GB of free disk space for the proof inputs and output,
in addition to the upstream build and its dependencies. The checker
imports the proof and builds a separate trusted environment for replay.
We used 32 GB of system memory on 64-bit Windows.

## What the proof checks

The proof has two parts. It rules out small subsets of occupied cells
using geometric inequalities, then proves every candidate assignment
contains at least one such subset. The second part branches on omitted
cells. The division into cells preserves continuous positions.

| Quantity | Count |
| --- | ---: |
| Candidate assignments of occupied cells | 94,143,280 |
| Representative obstruction proofs | 13,348 |
| Weighted contradiction steps, after pruning and sharing within records | 1,691,537 |
| Supports used after coordinate permutations | 79,335 |
| Coverage nodes | 466,280 |

The input hints and proof-producing programs have no authority to
assert a fact. The final [project checker](https://github.com/daniel-munro/leaps-in-bounds/blob/23affb42e8931919f3fd8fb55c8f5c6eae10157e/scripts/check_lean.lean)
replays all proof-module declarations on the trusted dependencies,
checks both theorem types against the statement and arguments in the
manifest, and walks their dependencies. The only allowed axioms are
`propext`, `Quot.sound` and `Classical.choice`. The two bounds have
no certificate premises.

For optional failure tests, run `python PROOF/mutations.py BUILD` in
a completed build, then from `BUILD` compile
`LeapsInBounds/Proofs/Packing27/Faults.lean` in the same Lean
environment with `BUILD` prepended to `LEAN_PATH`. This intentionally
failing module is outside the proof. Three valid controls pass. Eight
corruptions are rejected by the kernel on lines 9–13 and 15–17.
They alter a weight, drop an inequality justification, shrink a required
support, duplicate a case, give an invalid image, omit a final
intersection constraint, omit a child, or conflict with a known omission.

## Background and attribution

[Oler (1961)](https://doi.org/10.4153/CMB-1961-018-7) proves the
triangular-number case. [Graham and Lubachevsky, §2](https://arxiv.org/pdf/math/0406252#page=3)
describe numerical tests for 27 disks consistent with the conjecture.
[Payan (1997)](https://doi.org/10.1016/S0012-365X(96)00201-4)
proved the 14-disk case and stated that his method extends to 20.
An [independent formal proof for 20 disks](https://github.com/seshat1789/leaps-in-bounds/tree/4a9df14239ca3c1b5e8cd0d0bd4014047a71b3ec/research/circle-in-equilateral-20/formal) is available separately.

OpenAI Codex derived the argument, searched for certificates,
implemented both proof generators and ran the local checks. Separate
agent reviews covered the geometric reduction and verification code.
The [original geometric certificate](https://github.com/seshat1789/leaps-in-bounds/tree/24a27e82e52a3c3c55a455607dc6992a19777d8b/research/circle-in-equilateral-27) and the
[second Python checker](https://github.com/seshat1789/leaps-in-bounds/tree/aaa5bae97a3aa27da407b861bc3592623ceff25b/research/circle-in-equilateral-27/audit) provide additional routes to
check the result. The present formalization supersedes the earlier
conditional lower bound in the [preliminary Lean work](https://github.com/seshat1789/leaps-in-bounds/tree/35f70ec016df6cd7d19e11a51688e55e1b197377/research/circle-in-equilateral-27/formal).
Independent human review is welcome.
