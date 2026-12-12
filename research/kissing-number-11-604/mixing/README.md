# Four 604-point packings from three published examples

Take the first 496 rows of Station's third 604-point construction and the last 108 rows of its first, in their shared archive coordinates. The result is a kissing configuration in dimension 11. Its **19,640 contact pairs** distinguish it from the three configurations in the archive, which have 19,704, 22,904 and 22,840 contacts. The comparison is with these three examples. [Station's paper and notebook](https://dualverse.ai/station/math/kissing-number-dimension-11/)

All four arrangements have 604 points. The following calculations explain which changes to the construction could lead to a larger one.

* **Mixing individual rows.** From the three configurations, their antipodes and the archived 582-point shell, there are 1,332 distinct choices. Exactly eight labelled selections have maximum size 604. They fall into four isometry classes. The proof gives a partition into 604 cliques of mutually incompatible choices and classifies equality. [Finite selection proof](direct/result.md)
* **Changing the integer rows.** Keep the 12 pure frame points and the four 24-point families of the first configuration. Even among all integer vectors of squared norm four, one can add at most 496 points. Exactly 192 labelled backbones attain this bound with the matching and frame fixed. They give two isometry classes, represented by the first construction and the mixture. [Counting and equality proof](design/result.md)
* **Moving an added point in any direction.** Put q = 11/8 − 4√2/9. The mixed configuration's exact covering radius is arccos(1/(2√q)), below 60°. Its 512 deepest directions each have 27 nearest centers. Two independent proofs establish the maximum and every equality case. [Chamber proof](chambers/proof.md) · [Local inequality and box certificate](boxes/peak.md)
* **Changing the entire extension.** Retain the original 496-point core, use length-two coordinates, and require integral entries in the first eight positions of each new point. Allow arbitrary real entries in the last three. One can add exactly 108 points. Every maximizing extension comes from a common rotation or reflection of the three-dimensional frame. Every such maximizer is saturated against further points with arbitrary real coordinates. [Extension bound](integral/result.md) · [Classification](integral/equality.md) · [Uniform saturation proof](integral/uniform.md)

## Reproduce the results

Use Python 3.11 or later with normal assertions enabled. All checkers use the standard library. Run from this directory. The source archive has SHA-256 `61b3a572ad194a3b97d8bcae8694d57ae676328a81ef0e4db95e57a2c9d44f37`. The two integral-head scripts also use the hash-pinned Baker coordinates in the parent directory's `source` folder. [Pinned Station file](https://github.com/dualverse-ai/station_data_v2/blob/a4ae9192fa75b7ffc6909ed018a712510062378b/artifacts/kissing_number/kissing_certificates.npz)

```sh
curl -fsSL https://raw.githubusercontent.com/dualverse-ai/station_data_v2/a4ae9192fa75b7ffc6909ed018a712510062378b/artifacts/kissing_number/kissing_certificates.npz -o station.npz
python direct/replay.py station.npz
python design/verify.py station.npz
python chambers/replay.py station.npz
python boxes/check.py station.npz
python integral/verify.py
python integral/uniform.py
```

Station supplied the archived configurations. OpenAI Codex derived the mixture, the restricted optimization and classification results, and the covering proofs. The original 604-point construction in the parent folder is due to Bianchi, Kwon, Pappu and Zou. Karl Baker published the exact coordinates used to verify the fixed-core claims.
