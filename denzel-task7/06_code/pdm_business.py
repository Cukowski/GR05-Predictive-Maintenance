"""
pdm_business.py  -  turning RUL predictions into money
=======================================================

WHY THIS FILE EXISTS
--------------------
The professor's feedback is that the business case must be concrete. A model
that predicts RUL does not save money by itself; money is saved by the
MAINTENANCE DECISION the prediction enables. This file encodes that link:

    RUL prediction  ->  decision rule  ->  maintenance events  ->  cost

and compares four maintenance policies on exactly the same engines:

  1. CORRECTIVE  (run to failure)     - never remove early; every engine fails.
  2. FIXED INTERVAL (preventive)      - remove every engine after T flights,
                                         no matter how healthy it is.
                                         'Safety-first' version: T is chosen so
                                         that at most 2 % of past engines would
                                         have failed first (the realistic
                                         aviation benchmark).
  3. PREDICTIVE  (our solution)       - remove when the model's predicted RUL
                                         drops below a trigger threshold.
  4. ORACLE      (perfect knowledge)  - remove exactly `lead_time` flights
                                         before true end of life. Impossible in
                                         practice; it shows the ceiling.

THE KPI WE OPTIMISE: COST PER FLIGHT CYCLE
------------------------------------------
Removing early is not "free safety": the shop visit is paid either way, but
the engine flew fewer cycles for that money. So the fair comparison is

    cost per flight cycle = total maintenance cost / total flights flown

which rewards using as much of the engine's life as is SAFE.

SAFETY FIRST, THEN COST
-----------------------
Thresholds (fixed interval T, predictive trigger) are tuned on training
engines with a CONSTRAINT: at most 2 % in-service failures. Only among the
safe options do we pick the cheapest. A policy that saves money by letting
engines fail is not a business case in aviation.

ASSUMPTIONS (all editable, all labelled)
----------------------------------------
Defaults are HYPOTHETICAL scenario values chosen inside publicly reported
ranges (see 02_business_case/02_value_and_savings.md for sources):
  * planned shop visit cost       : 2.0  (USD million)   - narrow-body performance
                                    restorations are reported roughly in the
                                    0.5-3.5 M range depending on workscope
  * unscheduled premium           : 40 % - unplanned removals are reported to
                                    cost about 30-50 % more than planned work
  * disruption cost per failure   : 0.25 (USD million)   - aircraft-on-ground,
                                    replacement capacity, passenger
                                    compensation. PURELY ILLUSTRATIVE.
Change them with the CostAssumptions dataclass and re-run - the CONCLUSION
(predictive beats both alternatives when the model is reasonably accurate and
the trigger is chosen well) is what we present, not the exact dollar figure.

SCALE WARNING
-------------
N-CMAPSS engines reach end of life in roughly 60-100 flights because the
simulation uses ACCELERATED ageing (Arias Chao et al., 2021, Discussion);
real engines run thousands of cycles between shop visits. Absolute
'USD per cycle' figures from toy or N-CMAPSS data are therefore inflated.
Report RELATIVE results (% change vs. the alternative policies, % of life
used, failures avoided) - those transfer; the absolute rate does not.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict

import numpy as np
import pandas as pd


@dataclass
class CostAssumptions:
    planned_shop_visit_musd: float = 2.0
    unscheduled_premium: float = 0.40
    disruption_per_failure_musd: float = 0.25
    lead_time_cycles: int = 5      # flights needed to book a slot / line up a spare

    @property
    def unscheduled_event_musd(self) -> float:
        """Cost of ONE unplanned removal = premium shop visit + disruption."""
        return self.planned_shop_visit_musd * (1 + self.unscheduled_premium) + self.disruption_per_failure_musd


def _summarise(events: pd.DataFrame, policy: str, ca: CostAssumptions) -> dict:
    """events: one row per engine with columns eol, removed_at, failed (bool)."""
    cost = np.where(events["failed"], ca.unscheduled_event_musd, ca.planned_shop_visit_musd)
    flown = np.where(events["failed"], events["eol"], events["removed_at"])
    wasted = np.where(events["failed"], 0, events["eol"] - events["removed_at"])
    return {
        "policy": policy,
        "engines": len(events),
        "failures_in_service": int(events["failed"].sum()),
        "failure_rate_%": 100 * float(events["failed"].mean()),
        "mean_wasted_life_cycles": float(np.mean(wasted)),
        "life_used_%": 100 * float(np.sum(flown) / np.sum(events["eol"])),
        "total_cost_musd": float(np.sum(cost)),
        "cost_per_cycle_kusd": 1000 * float(np.sum(cost) / np.sum(flown)),
    }


def engine_lifetimes(df: pd.DataFrame, unit_col="unit", cycle_col="cycle", rul_col="RUL") -> pd.Series:
    """True end-of-life per engine = cycle + RUL (identical on every row of a run-to-failure history)."""
    return (df[cycle_col] + df[rul_col]).groupby(df[unit_col]).max()


def corrective_policy(eol: pd.Series, ca: CostAssumptions) -> dict:
    ev = pd.DataFrame({"eol": eol.values, "removed_at": eol.values, "failed": True})
    return _summarise(ev, "1 Corrective (run to failure)", ca)


def fixed_interval_policy(eol: pd.Series, interval: int, ca: CostAssumptions) -> dict:
    failed = eol.values <= interval
    removed = np.where(failed, eol.values, interval)
    ev = pd.DataFrame({"eol": eol.values, "removed_at": removed, "failed": failed})
    return _summarise(ev, f"2 Fixed interval (every {interval} flights)", ca)


def best_fixed_interval(train_eol: pd.Series, ca: CostAssumptions, candidates=None) -> int:
    """
    Pick the fixed interval that is cheapest on the TRAINING engines.
    We then evaluate it on held-out engines - a fair, strong benchmark
    (a planner would tune the interval on past fleet experience too).
    """
    if candidates is None:
        candidates = range(int(train_eol.min() * 0.5), int(train_eol.max()) + 1)
    best, best_cost = None, np.inf
    for T in candidates:
        c = fixed_interval_policy(train_eol, T, ca)["cost_per_cycle_kusd"]
        if c < best_cost:
            best, best_cost = T, c
    return int(best)


def safe_fixed_interval(train_eol: pd.Series, max_failure_rate: float = 0.02) -> int:
    """
    'Safety-first' fixed interval - closer to real aviation practice.
    Choose the LONGEST interval for which at most `max_failure_rate` of the
    training engines would have failed before removal. Safety is the
    constraint; cost is whatever it turns out to be.
    """
    best = int(train_eol.min()) - 1
    for T in range(1, int(train_eol.max()) + 1):
        if np.mean(train_eol.values <= T) <= max_failure_rate:
            best = T
    return max(best, 1)


def predictive_policy(df: pd.DataFrame, pred_col: str, trigger: float, ca: CostAssumptions,
                      unit_col="unit", cycle_col="cycle", rul_col="RUL", label=None) -> dict:
    """
    Decision rule used by a planner:
        after each completed flight, if predicted RUL <= trigger -> schedule removal.
    The removal happens `lead_time_cycles` flights later (time to book the shop
    slot and position a spare engine). If the engine reaches end of life before
    that, it is an in-service failure (unscheduled removal).

    A sensible trigger is lead_time + a safety buffer. Script 03 searches for
    the cheapest trigger on validation engines.
    """
    # Vectorised: end of life and first flight at which the trigger fires, per engine.
    eol = (df[cycle_col] + df[rul_col]).groupby(df[unit_col]).max()
    first_hit = df.loc[df[pred_col] <= trigger].groupby(unit_col)[cycle_col].min()
    planned = (first_hit.reindex(eol.index) + ca.lead_time_cycles)
    failed = planned.isna() | (planned >= eol)
    removed = np.where(failed, eol, planned)
    events = pd.DataFrame({"unit": eol.index, "eol": eol.values.astype(int),
                           "removed_at": removed.astype(int), "failed": failed.values})
    name = label or f"3 Predictive (trigger RUL<={trigger:g})"
    return _summarise(events, name, ca)


def oracle_policy(eol: pd.Series, ca: CostAssumptions) -> dict:
    removed = np.maximum(eol.values - ca.lead_time_cycles, 1)
    ev = pd.DataFrame({"eol": eol.values, "removed_at": removed, "failed": False})
    return _summarise(ev, "4 Oracle (perfect foresight)", ca)


def best_trigger(df: pd.DataFrame, pred_col: str, ca: CostAssumptions, candidates=None,
                 max_failure_rate: float | None = 0.02, **kw) -> float:
    """
    Cheapest trigger threshold on the given (training/validation) engines.
    With max_failure_rate set (default 2 %), only triggers that keep in-service
    failures at or below that rate are allowed: SAFETY FIRST, THEN COST.
    Raise ValueError if no trigger meets the constraint.
    """
    if candidates is None:
        candidates = np.arange(ca.lead_time_cycles, ca.lead_time_cycles + 41, 1)
    best_t, best_cost = None, np.inf
    for t in candidates:
        r = predictive_policy(df, pred_col, t, ca, **kw)
        if max_failure_rate is not None and r["failure_rate_%"] > 100 * max_failure_rate:
            continue
        if r["cost_per_cycle_kusd"] < best_cost:
            best_t, best_cost = t, r["cost_per_cycle_kusd"]
    if best_t is None:
        raise ValueError("No candidate trigger meets the validation failure constraint.")
    return float(best_t)


def compare_policies(test_df: pd.DataFrame, pred_col: str, trigger: float, safe_interval: int,
                     ca: CostAssumptions, cost_optimal_interval: int | None = None, **kw) -> pd.DataFrame:
    """
    Compare policies on the SAME held-out engines.
    The reference for '% vs fixed interval' is the SAFETY-FIRST fixed interval,
    because a schedule that lets many engines fail is not an acceptable option
    in aviation. The cost-optimal fixed interval can be shown for contrast.
    """
    eol = engine_lifetimes(test_df, **{k: v for k, v in kw.items() if k in ("unit_col", "cycle_col", "rul_col")})
    rows = [corrective_policy(eol, ca)]
    if cost_optimal_interval is not None:
        r = fixed_interval_policy(eol, cost_optimal_interval, ca)
        r["policy"] = f"2b Fixed interval, cost-optimal ({cost_optimal_interval} fl.)"
        rows.append(r)
    r = fixed_interval_policy(eol, safe_interval, ca)
    r["policy"] = f"2 Fixed interval, safety-first ({safe_interval} fl.)"
    rows.append(r)
    rows.append(predictive_policy(test_df, pred_col, trigger, ca, **kw))
    rows.append(oracle_policy(eol, ca))
    res = pd.DataFrame(rows)
    ref = res.loc[res["policy"].str.startswith("2 "), "cost_per_cycle_kusd"].iloc[0]
    res["cost_vs_safe_fixed_%"] = 100 * (res["cost_per_cycle_kusd"] / ref - 1)
    return res


def assumptions_table(ca: CostAssumptions) -> pd.DataFrame:
    d = asdict(ca)
    d["unscheduled_event_musd (derived)"] = ca.unscheduled_event_musd
    return pd.DataFrame({"assumption": list(d.keys()), "value": list(d.values())})
