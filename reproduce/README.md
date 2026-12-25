# Computational details

Run `python3 reproduce.py` at the repository root. The default command checks the paper files against [their hashes](../paper/SHA256SUMS), computes the examples and compares all seven files in `results/` byte for byte. It writes nothing. To replace those files after changing the computation, use `python3 reproduce.py --write` and inspect the diff. This option still checks the numerical claims against the LaTeX but skips the file hashes. Keep Python assertions enabled.

## Two-dimensional exchange

[exchange.py](exchange.py) starts at the origin in the coordinates $y=2z$. For each coordinate and each value of the other bit, it partitions the threshold line at the three integer cut points from Example 5.1. Each nontrivial unit interval contributes a rate of 1/16. The search visits every successor until the reachable set closes. The 19 states form seven classes under coordinate exchange and simultaneous sign reversal. The code checks that every state in a class yields the same row and cost.

[generator.csv](../results/generator.csv) gives the representative, seven entries of $16A$ and the cost $16f$. These integers are checked against the printed matrix and vector. For the time-1/2 law, the stochastic matrix $I+A/2$ allows a Poisson series with mean one. The first 15 terms use rational arithmetic. The remaining unnormalised weights sum to at most $16/(15\cdot15!)$. Bounding the numerator and denominator separately encloses the shared cost and the two individual atom probabilities in intervals of width below $10^{-12}$.

The optimal coefficient follows from the one-odd and two-odd parity probabilities, with squared lengths 5/16 and 1/8. Reflection makes the prescribed mean zero. The exchange uses the smaller of the two available masses. [The diagram](../results/exchange.svg) shows that specific exchange.

## Scalar distances

[scalar.py](scalar.py) uses $h=1/(8N)$. The integer index $r$ counts half units of cumulative readings. After $b$ blocks the state is $1/4+h(b/4-r/2)$. All transition probabilities have denominator $64N$. The recursions accumulate integer weights separately for the two laws. The unsmoothed distance and the signed mean difference are computed as fractions.

For $c>0$ the calculation works in units of $h$. It represents the difference of the two distribution functions by a signed Gaussian mixture. On the right it uses survival functions to reduce cancellation. Between successive sign changes it integrates with the Gaussian primitive $t\Phi(t/c)+c\phi(t/c)$, where $\Phi$ and $\phi$ are the standard normal distribution function and density. The two infinite endpoints of the primitive are fixed by the total mass and the mean.

The search brackets sign changes on the half-step grid subdivided into 12 parts, with extra points near each atom. Bisection uses 53 iterations. At the [table](../results/table-1.csv) scales a second run with 64 subdivisions must agree within $2\cdot10^{-12}$. This is a numerical stability check. It does not certify the location of every zero.

The limit uses the odd sine series in Section 7. Equation (7.2) gives the crossing at the quarter period. Below that scale, symmetry reduces the negative part of the flow to one root and a sum of cosines. Above it the mean suffices. The series stops at the first normalised coefficient smaller than $10^{-18}$. At zero noise the unsmoothed formula applies directly.

[The graph](../results/plateau.svg) connects computed points at increments of 0.005 and at the threshold. In [curves.csv](../results/curves.csv) the last two columns subtract the corresponding row means. Only the right panel multiplies the excess by 1,000. [figures.py](figures.py) writes both figures as standalone SVG.

## Further checks

[checks.py](checks.py) covers four other calculations.

* Example 2.1 gives a gap of at least 25/1024 if the Euclidean mean constraint is dropped.
* For Proposition 3.1, [dependence.csv](../results/dependence.csv) reports the lower bound, the bounded test function's contribution and the total variation distance to the product of the true marginals. Each is divided by $h\sqrt N$. The script enumerates joint counts exactly on 15 meshes. The paper proves the bound for any independent replacement.
* Section 6.2 takes one block with $h=6$. The two endpoint laws agree, illustrating the role of the interior condition.
* Section 8.2 checks the largest low-frequency ratio and the upper bound for the tail. The largest ratio lies between $1/\sqrt2$ and one. The doubled frequency rules out positivity even though each individual inequality holds.

No training data, random seeds, simulations or external services enter these calculations.
