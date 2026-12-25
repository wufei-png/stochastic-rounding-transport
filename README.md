# Optimal terminal coupling and resolution limits in stochastic rounding with feedback

[Fei Wu](https://orcid.org/0009-0008-1508-7635) · Shanghai Jiao Tong University, China · [Email](mailto:wufeii.sjtu@gmail.com)

[Paper (25 pages)](paper/Optimal-terminal-coupling-and-resolution-limits-in-stochastic-rounding-with-feedback.pdf) · [Author source](paper/manuscript/main.tex) · [Table 1](results/table-1.csv) · [Methods](reproduce/README.md) · [Release v1.0.1](https://github.com/wufei-png/stochastic-rounding-transport/releases/tag/v1.0.1)

A coarse step reads the state once. Two half steps read it twice, reusing the first thresholds at the midpoint. Sharing these thresholds across the two simulations gives a natural pairing. Can we save cost by changing partners after the last step?

## Run the examples

From the repository root or the unpacked release, run

```sh
python3 reproduce.py
```

The calculation runs offline on a CPU with Python 3.10 or later and its standard library. It reconstructs the jump rates, compares the numbers directly with the LaTeX, and regenerates the tables and figures in memory. A successful run prints the table and ends with `PASS`. See [numerical results](results/numbers.txt) and the separate [PDF build instructions](paper/README.md).

## How much can a different pairing save?

The two terminal laws are fixed. Any coupling of them is allowed, even one that cannot be implemented by sharing random draws step by step. For symmetric positive definite linear feedback, both chains start at the same equilibrium inside a rounding cell. As the step size $h$ tends to zero with $Nh$ tending to a positive finite time, sharing minimises the leading expected cost for $|y-x|^p$ exactly when the matrix is diagonal in the rounding coordinates. Here $1 \le p < \infty$ and there is no observation noise.

A midpoint reading rarely changes. When it does, the fine count can land halfway between two coarse counts. Changing the coarse partner moves the displacement by a whole lattice vector. With nonorthogonal lattice directions, two half steps can reinforce one another. Switching partners can shorten that displacement while leaving the other length unchanged.

![Two pairs before and after exchanging their fine endpoints. One squared length falls from 9/8 to 1/8, the other stays at 5/16.](results/exchange.svg)

In Example 5.1, the matrix has diagonal entries 1 and off-diagonal entries 1/2. The equilibrium is the cell centre and the terminal time is 1/2. In units of $h$, the coarse points are $A=(0,0)$ and $B=(1,1/2)$ after translation. The fine points are $U=(1/2,1/4)$ and $V=(3/4,3/4)$. Exchange equal masses so both endpoint laws stay intact. Each unit of mass taken from each pair saves one unit of squared length.

| Limiting expected squared distance divided by $h^2$ | Value |
| --- | ---: |
| Shared thresholds | 0.10993541 |
| Optimal terminal coupling | 0.10360690 |
| Full reduction | 0.00632851 |

The displayed exchange accounts for 0.00235255 of the reduction. Optimising over all terminal pairings saves **5.76% of the squared cost**. The corresponding percentage for the distance itself would differ.

## Why does a plateau appear?

Add Gaussian noise of standard deviation $ch$ to each marginal and optimise the pairing of the observations. In Table 1 the feedback coefficient is 1, the equilibrium is 1/4 and $Nh=1/8$. The curves show the first Wasserstein distance divided by $h$.

![Normalised distances at three mesh sizes and in the limit. The magnified excess is positive for N = 16 at c = 0.22 and zero in the limit.](results/plateau.svg)

On each of these meshes the extreme atoms force the two smoothed distribution functions to cross at every finite noise level. The area where the coarse distribution function falls below the fine one contributes twice to the excess over the mean difference. Under the interior condition (6.1) the distance decreases strictly.

Now hold $c$ fixed and refine the mesh. At and above the threshold of approximately 0.217586 in this example, the limiting flow has one sign. The excess vanishes even though it was positive on every mesh. At $c=0.22$ the row for $N=16$ still has an excess of 0.00055447. The exact threshold solves (7.2). In one dimension a finite plateau occurs for the first Wasserstein distance precisely when the equilibrium is off centre. For $p>1$ the limiting distance keeps decreasing at every finite noise level.

[Download the plotted values](results/curves.csv) or see [Section 7.1 in the source](paper/manuscript/sections/circle.tex).

## Cite and verify

Fei Wu (2026). *Optimal terminal coupling and resolution limits in stochastic rounding with feedback*. Author manuscript and reproducibility materials, [v1.0.1](https://github.com/wufei-png/stochastic-rounding-transport/releases/tag/v1.0.1).

The [earlier paper](https://github.com/wufei-png/stochastic-rounding-feedback/releases/tag/v1.1.2) bounds the difference under shared draws. This paper optimises over terminal pairings at the scale of that bound.

[BibTeX for the paper](CITATION.bib) · [Software citation](CITATION.cff) · [First release](https://github.com/wufei-png/stochastic-rounding-transport/releases/tag/v1.0.0)

In v1.0.1 the manuscript lists Shanghai Jiao Tong University, China, acknowledges the research group's help and cites the [26 December edition of reference 19](https://github.com/wufei-png/stochastic-rounding-feedback/releases/tag/v1.1.2). The mathematical text, code, figures and numerical results are unchanged.

The release contains a checksum file for the downloads. In a Git checkout with OpenSSH and a recent Git, verify the signed tag and commit using a trusted copy of the author's public key.

```sh
git -c gpg.ssh.allowedSignersFile="$PWD/reproduce/allowed_signers" verify-tag v1.0.1
git -c gpg.ssh.allowedSignersFile="$PWD/reproduce/allowed_signers" verify-commit 'v1.0.1^{commit}'
```

Check the [signing key](https://github.com/wufei-png) independently before trusting a file from the download. The Ed25519 fingerprint is `SHA256:HwYAdDENGV99kxXntC7NXzysw+alqqjNCSUrQOK/5JA`.

© 2026 Fei Wu. The author has granted no additional reuse licence. See the [paper notes](paper/README.md) for the third-party typesetting files and the manuscript's disclosure of AI use.
