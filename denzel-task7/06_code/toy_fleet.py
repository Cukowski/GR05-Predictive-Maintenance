"""
toy_fleet.py  -  a SMALL, ILLUSTRATIVE stand-in for the N-CMAPSS data
=====================================================================

WHY THIS FILE EXISTS
--------------------
The real N-CMAPSS files are large HDF5 files (our DS01 + DS02 selection alone
holds about 14.2 million raw readings). We want every business script in this
folder to run on any laptop in a few seconds, so that anyone - technical or
not - can reproduce the figures before a presentation.

This module therefore generates a *toy* fleet that follows the SAME RECIPE the
N-CMAPSS authors describe (Arias Chao et al., 2021, Data 6(1):5, Sections 2-3):

  1. Each engine is assigned ONE flight class for its whole life
     (class 1 = short 1-3 h, class 2 = medium 3-5 h, class 3 = long 5-7 h).
  2. Wear has three parts:
       - initial wear   (manufacturing tolerance, random, small)
       - normal wear    (linear, slope -0.001 per flight)
       - abnormal wear  (exponential), which STARTS when the energy the
                         component has absorbed exceeds a random threshold.
     Because longer, higher-thrust flights put more energy into the engine,
     the abnormal phase starts EARLIER (in cycles) for long-haul engines.
     -> This is the "technical validation depends on the flight profile" point.
  3. Sensors are a NONLINEAR function of (flight conditions, hidden health):
         sensors = F(flight_conditions, health)
     -> This is the "non-linear system model" point. A sensor can read high
        either because the engine is worn OR because the flight was demanding.
  4. End of life (EoL) is reached when the degradation crosses a limit,
     or after 100 flights (the same cap the N-CMAPSS paper uses).
  5. Measurement noise is added.

WHAT THIS FILE IS NOT
---------------------
* It is NOT N-CMAPSS and NOT the C-MAPSS engine model. The equations below are
  deliberately simple and hand-tuned so that the toy engines behave in the same
  qualitative way (lifetimes of roughly 50-100 flights, earlier fault onset for
  long flights, nonlinear sensor response).
* Numbers produced from this toy fleet are for EXPLAINING the method and the
  business logic. They are NOT results about real engines and must never be
  presented as measured savings.

Our real results come from the Task 4 prepared dataset
(data/processed/task4-v1-f8ab427897d5/). Script 05 can run on those files.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Flight-class definitions (ranges loosely follow Arias Chao et al., 2021,
# Table 1 and Section 3.4.1: class 1 short & low, class 3 long & high).
# ---------------------------------------------------------------------------
FLIGHT_CLASSES = {
    1: dict(name="short (1-3 h)", hours=(1.0, 3.0), alt_kft=(18.0, 26.0),
            mach=(0.55, 0.68), tra=(70.0, 80.0)),
    2: dict(name="medium (3-5 h)", hours=(3.0, 5.0), alt_kft=(28.0, 34.0),
            mach=(0.70, 0.78), tra=(78.0, 86.0)),
    3: dict(name="long (5-7 h)", hours=(5.0, 7.0), alt_kft=(33.0, 38.0),
            mach=(0.78, 0.84), tra=(84.0, 92.0)),
}

MAX_CYCLES = 100          # N-CMAPSS also stops simulations after ~100 cycles
FAILURE_LIMIT = 0.12      # toy degradation level that defines end of life


def _sensor_response(alt_kft, mach, tra, d, rng):
    """
    The toy 'nonlinear system model':  sensors = F(w, theta).

    w     = flight conditions (altitude, Mach, throttle angle TRA)
    theta = hidden health, represented here by one degradation number d
            (0 = brand-new engine, FAILURE_LIMIT = end of life)

    Two things make this NONLINEAR, exactly like the real C-MAPSS model:
      * squared terms in the flight conditions, and
      * the effect of wear is MULTIPLIED by how hard the engine is pushed
        (the (tra/85)**2 factor). The same amount of wear shows up more
        strongly on a demanding flight than on an easy one.
    """
    n = np.shape(d)
    # T48: exhaust gas temperature after the high-pressure turbine [K]
    t48 = (600 + 4.0 * tra - 1.5 * alt_kft + 40 * mach ** 2
           + 0.02 * (tra - 80) ** 2
           + 900 * d * (tra / 85) ** 2
           + rng.normal(0, 2.0, n))
    # Nc: core shaft speed [rpm]
    nc = (7000 + 25 * tra + 8 * alt_kft
          - 300 * d * (tra / 85)
          + rng.normal(0, 5.0, n))
    # Wf: fuel flow [kg/s]
    wf = (0.20 + 0.012 * tra - 0.004 * alt_kft + 0.30 * mach
          + 1.5 * d * (tra / 85) ** 1.5
          + rng.normal(0, 0.005, n))
    # Ps30: static pressure at the high-pressure compressor outlet [kPa]
    ps30 = (900 + 18 * tra - 20 * alt_kft
            - 400 * d
            + rng.normal(0, 3.0, n))
    return t48, nc, wf, ps30


def simulate_engine(unit: int, flight_class: int, rng: np.random.Generator) -> pd.DataFrame:
    """Simulate one engine from first flight to end of life (one row = one flight)."""
    fc = FLIGHT_CLASSES[flight_class]

    # --- hidden, engine-specific properties ---------------------------------
    d0 = rng.uniform(0.0, 0.01)              # initial wear (manufacturing tolerance)
    energy_threshold = rng.normal(46.0, 5.0)  # how much 'excitation energy' it tolerates
    a = rng.uniform(0.001, 0.003)            # abnormal-wear speed  (paper: U(0.001, 0.003))
    b = rng.uniform(1.4, 1.6)                # abnormal-wear shape  (paper: U(1.4, 1.6))

    rows = []
    energy = 0.0
    onset_cycle = None
    for cycle in range(1, MAX_CYCLES + 1):
        # --- this flight's operating conditions (drawn from its class) -------
        hours = rng.uniform(*fc["hours"])
        alt = rng.uniform(*fc["alt_kft"])
        mach = rng.uniform(*fc["mach"])
        tra = rng.uniform(*fc["tra"])

        # --- energy absorbed on this flight drives the fault onset ----------
        # Longer flights at higher thrust add more energy per flight.
        energy += 1.0 + 0.25 * (tra / 100) ** 2 * hours
        if onset_cycle is None and energy > energy_threshold:
            onset_cycle = cycle

        # --- degradation: initial + normal (linear) + abnormal (exponential) -
        d = d0 + 0.001 * cycle
        if onset_cycle is not None:
            t_ab = cycle - onset_cycle
            d += 0.10 * (np.exp(a * t_ab ** b) - 1.0)
        d += rng.normal(0, 0.0005)            # small process noise

        t48, nc, wf, ps30 = _sensor_response(alt, mach, tra, d, rng)
        rows.append(dict(unit=unit, cycle=cycle, flight_class=flight_class,
                         flight_hours=hours, alt_kft=alt, mach=mach, tra=tra,
                         T48_K=t48, Nc_rpm=nc, Wf_kg_s=wf, Ps30_kPa=ps30,
                         degradation_hidden=d,
                         hs=1 if onset_cycle is None else 0))
        if d >= FAILURE_LIMIT:
            break

    df = pd.DataFrame(rows)
    eol = int(df["cycle"].max())
    df["eol_cycle"] = eol
    df["onset_cycle"] = onset_cycle if onset_cycle is not None else eol
    # RUL label exactly as in N-CMAPSS: flights remaining until end of life
    df["RUL"] = eol - df["cycle"]
    return df


def simulate_fleet(n_units: int = 60, seed: int = 7,
                   class_probs=(1 / 3, 1 / 3, 1 / 3)) -> pd.DataFrame:
    """Simulate a fleet; each engine keeps one flight class for life."""
    rng = np.random.default_rng(seed)
    classes = rng.choice([1, 2, 3], size=n_units, p=class_probs)
    engines = [simulate_engine(u + 1, int(c), rng) for u, c in enumerate(classes)]
    return pd.concat(engines, ignore_index=True)


def add_history_features(df: pd.DataFrame, cols=("T48_K", "Nc_rpm", "Wf_kg_s")) -> pd.DataFrame:
    """
    Backward-looking ('causal') features, mirroring our Task 4 design:
    trailing 3-flight mean and change since the previous flight.
    Only the current and EARLIER flights of the SAME engine are used,
    so the model never peeks into the future.
    """
    out = df.sort_values(["unit", "cycle"]).copy()
    g = out.groupby("unit", group_keys=False)
    for c in cols:
        out[f"{c}_trailing3"] = g[c].transform(lambda s: s.rolling(3, min_periods=1).mean())
        out[f"{c}_delta_prev"] = g[c].diff().fillna(0.0)
    return out


SENSOR_COLS = ["T48_K", "Nc_rpm", "Wf_kg_s", "Ps30_kPa"]
CONDITION_COLS = ["alt_kft", "mach", "tra", "flight_hours"]
HIDDEN_COLS = ["degradation_hidden", "hs", "eol_cycle", "onset_cycle"]  # never model inputs


if __name__ == "__main__":
    fleet = simulate_fleet(n_units=90, seed=7)
    life = fleet.groupby("unit").agg(flight_class=("flight_class", "first"),
                                     eol=("eol_cycle", "first"),
                                     onset=("onset_cycle", "first"))
    print("Toy fleet:", fleet["unit"].nunique(), "engines,", len(fleet), "flights")
    print(life.groupby("flight_class")[["onset", "eol"]].describe().round(1))
