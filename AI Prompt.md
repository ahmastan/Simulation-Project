# Stock/Bond Portfolio Simulation

Write and run a Python script (numpy) that simulates a $1 investment under the toy model below and prints tables of outcome percentiles. The model is deliberately crude, implement exactly the rules below, don't add realism, correlation, or mean reversion that isn't specified.

## Model

- **Stocks**: each year, the invested value is multiplied by a factor drawn fresh and independently from Uniform(0.7, 1.5).
- **Bonds**: each year, the invested value is multiplied by a factor drawn fresh and independently from Uniform(0.9, 1.2).
- In any given year, the stock factor and bond factor are independent of each other and of every other year's factors.
- **Rebalanced mix** (e.g. 1/3 bonds + 2/3 stocks): at the start of each year, split the current balance into those weights, grow each piece by that year's factor, and recombine:

  `balance = balance * (bond_weight * bond_factor + stock_weight * stock_factor)`

  Doing this every year is exactly "rebalance to the target ratio annually."

## Runs

For every (allocation × years) combination below, run **exactly 10,001 independent trials** starting from $1 and report the **1st, 5th, 20th, 50th, 80th, 95th, 99th percentiles** of the ending dollar value:

- **Allocations**: 100% stocks · 100% bonds · 1/3 bonds + 2/3 stocks (rebalanced annually)
- **Years invested**: 50, 40, 30, 20, 10

That's 15 scenarios (3 allocations × 5 horizons).

*Why the horizon grid*: the shorter durations double as the answer to "what if I wait N years before investing, then invest for the rest of a 50-year window?", idle cash neither grows nor shrinks, so waiting 10 years then investing for 40 gives exactly the same outcome distribution as just investing for 40 years. Rather than assume which single allocation that follow-up was about, this covers all of them.

## Implementation notes

- Vectorize with numpy, no per-trial Python loops. For the two single-asset allocations, draw a full `(10001, years)` factor matrix at once and take the product across years. For the rebalanced mix, loop over years only (≤50 iterations), applying one vectorized update across all 10,001 trials per iteration.
- Seed the RNG (`np.random.default_rng(seed)`) so results are reproducible; make the seed easy to change.
- Print clear table(s) to the console for a quick look, one row per scenario and one column per percentile. Across these 15 scenarios the requested percentiles land roughly between $0.40 and $1,300, comma-separate the larger values and keep at least two decimal places so the smaller ones stay readable.
- **Also save the results to a CSV file** (e.g. `simulation_results.csv`). Use plain numeric values with no `$` signs or comma separators, so it stays machine-readable. One row per scenario (15 rows total), with columns `allocation`, `years`, `p1`, `p5`, `p20`, `p50`, `p80`, `p95`, `p99`. A pandas DataFrame makes both outputs easy, format a copy for the console print, and call `.to_csv(...)` on the unformatted one.
- Put the trial count, year list, allocation weights, and the two uniform ranges as named constants near the top of the file so they're easy to change later.

Write the script, run it, and show me the resulting table(s) plus the CSV file.
