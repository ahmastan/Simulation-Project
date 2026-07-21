import numpy as np
import pandas as pd

# Named constants
SEED = 42
N_TRIALS = 10_001
YEARS_LIST = [50, 40, 30, 20, 10]

STOCK_RANGE = (0.7, 1.5)
BOND_RANGE = (0.9, 1.2)

# allocation name -> (bond_weight, stock_weight)
ALLOCATIONS = {
    "100% Stocks": (0.0, 1.0),
    "100% Bonds": (1.0, 0.0),
    "1/3 Bonds + 2/3 Stocks (rebalanced)": (1 / 3, 2 / 3),
}

PERCENTILES = [1, 5, 20, 50, 80, 95, 99]
PERCENTILE_COLS = [f"p{p}" for p in PERCENTILES]

CSV_PATH = "simulation_results.csv"


# Simulation helpers
def simulate_single_asset(rng, low, high, years, n_trials):
    """Fully vectorized: draw the whole (n_trials, years) factor matrix at
    once and take the product across years."""
    factors = rng.uniform(low, high, size=(n_trials, years))
    return np.prod(factors, axis=1)


def simulate_rebalanced(rng, bond_weight, stock_weight, years, n_trials):
    """Loop over years (<=50 iterations); each iteration is one vectorized
    update across all n_trials trials, rebalancing to the target weights."""
    balance = np.ones(n_trials)
    for _ in range(years):
        bond_factors = rng.uniform(BOND_RANGE[0], BOND_RANGE[1], size=n_trials)
        stock_factors = rng.uniform(STOCK_RANGE[0], STOCK_RANGE[1], size=n_trials)
        balance = balance * (bond_weight * bond_factors + stock_weight * stock_factors)
    return balance


def run_scenario(rng, allocation_name, bond_weight, stock_weight, years):
    if bond_weight == 1.0 and stock_weight == 0.0:
        ending = simulate_single_asset(rng, BOND_RANGE[0], BOND_RANGE[1], years, N_TRIALS)
    elif stock_weight == 1.0 and bond_weight == 0.0:
        ending = simulate_single_asset(rng, STOCK_RANGE[0], STOCK_RANGE[1], years, N_TRIALS)
    else:
        ending = simulate_rebalanced(rng, bond_weight, stock_weight, years, N_TRIALS)

    pct_values = np.percentile(ending, PERCENTILES)
    row = {"allocation": allocation_name, "years": years}
    row.update(dict(zip(PERCENTILE_COLS, pct_values)))
    return row


# Run all scenarios
def main():
    rng = np.random.default_rng(SEED)

    rows = []
    for allocation_name, (bond_weight, stock_weight) in ALLOCATIONS.items():
        for years in YEARS_LIST:
            rows.append(run_scenario(rng, allocation_name, bond_weight, stock_weight, years))

    results = pd.DataFrame(rows, columns=["allocation", "years"] + PERCENTILE_COLS)

    # Save unformatted, machine-readable CSV
    results.to_csv(CSV_PATH, index=False)

    # Build a formatted copy for console display
    display = results.copy()
    for col in PERCENTILE_COLS:
        display[col] = display[col].map(lambda v: f"{v:,.2f}")

    pd.set_option("display.width", 160)
    pd.set_option("display.max_columns", None)

    print(f"Simulation: {N_TRIALS:,} trials per scenario, seed={SEED}\n")
    for allocation_name in ALLOCATIONS:
        subset = display[display["allocation"] == allocation_name].drop(columns="allocation")
        print(f"=== {allocation_name} ===")
        print(subset.to_string(index=False))
        print()

    print(f"Saved machine-readable results to {CSV_PATH}")


if __name__ == "__main__":
    main()
