# EV battery recycling incentives under imperfect verification

This repository reproduces the numerical analysis in Section 6.3 of the reviewed LiBchain manuscript, using the model in Section 4. It includes the data behind Figures 7–11, editable SVG plots, and numerical checks. The implementation was reconstructed from the equations and experiment settings after the original temporary script became unavailable. Plot styling and sampling may differ from the manuscript.

## Run from the repository root

Use Python 3.10 or later. Tested with Python 3.12. Only the standard library is required. No downloads, credentials, blockchain node, or input data are needed.

```sh
python3 -m unittest -v
python3 reproduce.py
```

On Windows use `py -3` in place of `python3`. The second command creates or overwrites the named files in `results/`. Open the SVG files in a browser. The included CSV and SVG files are reference outputs. To compare against a fresh run, run the commands in a second copy or inspect the changes with `git diff -- results`. Compare numeric values with a tolerance of 1e-6 across platforms. No random draws or seeds are used.

## Experiment map

| Output in results/ | What varies | What to read |
|---|---|---|
| policy.csv | d = 2, 3 and φ = 0.65, 0.85 | Four optimized uniform scenarios |
| verification_value.csv | d = 2, 3 | Verification threshold and gross gain from 0.65 to 0.85 |
| figure7.csv and figure7.svg | φ from 0.5 to 1 by 0.001 for each d | Optimal subsidy and pollution under uniform preferences |
| figures8_9.csv, figure8.svg and figure9.svg | s from 0 to 0.95 by 0.001, φ = 1 | Shares and purchase prices for both distributions |
| figure10.csv and figure10.svg | Δp from 0.3 to 0.9, p₂ = 0.4 | Optimal subsidy by pollution gap and damage |
| figure11.csv and figure11.svg | Δv from 0 to 0.8, v₂ = 1.6 | Optimal subsidy by value advantage and damage |

Each heatmap uses 31 equally spaced gap values and 41 equally spaced damage values from 0 to 3, including endpoints. Both panels use φ = 1 and share a color scale within each figure. The heatmaps contain 2,542 rows each across the two distributions.

## Model and assumptions

Baseline net recovery values are v₁ = 2 and v₂ = 1.6. Pollution intensities are p₁ = 1 and p₂ = 0.4. All values are illustrative and normalized per pack. The analysis covers packs already routed to material recycling. Every owner chooses either an informal recycler (1) or a certified recycler (2). Genuine claims are paid. Each informal owner can make one free false claim, rejected with probability φ. This probability reflects combined checks and audits and is assumed exogenous.

- `model.py` defines the baseline in Market and solves Eqs. (13)–(26). The uniform solution is analytic. For Beta(2,2), F(z) = 3z² − 2z³. Bisection solves Eq. (16) on the unit interval.
- `optimal` clips Eq. (41) to the feasible uniform range. For Beta(2,2) it searches 1,501 cutoffs between the zero certified price and zero subsidy boundaries, refines the best neighborhood by 60 ternary search steps, and compares endpoints. This numerical procedure is designed for the reported grids. It does not establish global optimality for arbitrary markets.
- `reproduce.py` defines the sweeps, checks interior heatmap solutions and writes CSVs. `plots.py` draws the figures from the same rows.
- `test_model.py` checks reported values, finite differences for Eq. (25), deviations over 2,001 bids per firm from zero to net recovery value, and policy outcomes against a separate subsidy grid. These are numerical checks of selected cases.

## Reading the CSV files

The distribution field dist is uniform or beta22. The fields dp and dv are the differences between firms 1 and 2 in pollution and recovery value. The fields phi, d and s give detection probability, damage per pollution unit and nominal subsidy. For Figures 8–9, s is imposed and d defaults to zero because damage does not enter price formation.

The cutoff z separates owners by environmental valuation. Fields q1 and q2 give actual shares, x1 and x2 give recycler bids, and rho measures the derivative of x2 + s with respect to s. Pollution is the share-weighted intensity. Leakage equals s(1 − φ)q1. Spending includes both leakage and s q2. Loss equals d times pollution plus spending. Gross gain is the reduction in minimized loss before additional verification costs, as in Eq. (43).

## Expected results

| d | φ | Optimal s | Pollution | Loss |
|---|---|---|---|---|
| 2 | 0.65 | 0.00000 | 0.73333 | 1.46667 |
| 2 | 0.85 | 0.04844 | 0.71961 | 1.46572 |
| 3 | 0.65 | 0.02367 | 0.72821 | 2.19987 |
| 3 | 0.85 | 0.40138 | 0.61961 | 2.13533 |

Gross gains are 0.00094 and 0.06454 for d = 2 and 3 respectively. The corresponding detection thresholds are 0.81818 and 0.64286. At zero subsidy and perfect verification, pass-through is 0.6667 under uniform preferences and 0.7135 under Beta(2,2).

## Scope of reproduction

Section 6.2 and Figure 6 describe a separate laboratory experiment. Reproducing those measurements requires the prototype software, Fabric configuration and chaincode, Caliper workload definitions, test inputs and raw logs. Those materials were unavailable. The manuscript describes different network configurations for the deployment and benchmark, so the tested configuration needs confirmation. The simulations use no fleet observations or measured detection rates.
