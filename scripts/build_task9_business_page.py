"""Build the Task 9 business-impact page, report, charts and table.

Every number is read from the frozen Task 9 outputs and the modeling
configuration; nothing is refitted. Run from the repository root:

    python scripts/build_task9_business_page.py

Outputs
    business.html                                   GitHub Pages view
    docs/14-task9-business-impact.md                Markdown view for GitHub
    reports/results/task9/business-impact.csv       Money table per policy
    reports/results/task9/business-hypotheses.csv   Hypothesis and criteria checks
    reports/figures/task9/business-*.svg            Three charts
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

import re

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "reports/results/task9"
FIGURES = ROOT / "reports/figures/task9"

LABELS = {
    "fixed_schedule": "Fixed schedule", "mean_rul": "Constant RUL",
    "age_based": "Age baseline", "linear_20": "Linear regression",
    "forest_20": "Random forest", "lifetime_ridge_a100": "Lifetime Ridge",
}
ORDER = ["fixed_schedule", "age_based", "linear_20", "forest_20", "lifetime_ridge_a100"]
SELECTED = "lifetime_ridge_a100"

# Two-pole palette checked with the dataviz validator (CVD ΔE ≥ 19, contrast ≥ 3:1).
SAVE, COST, NEUTRAL = "#1d6fa5", "#c3441f", "#8a918a"
INK, MUTED, GRID = "#1e2926", "#58635d", "#cdcec4"
FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"


# --------------------------------------------------------------------------- data
def load():
    config = json.loads((ROOT / "config/modeling.json").read_text())["policy"]
    test = pd.read_csv(RESULTS / "test-policy.csv").set_index("model")
    val = pd.read_csv(RESULTS / "validation-policy.csv").set_index("model")
    metrics = pd.read_csv(RESULTS / "test-metrics.csv").set_index("model")
    dev = pd.read_csv(RESULTS / "development-metrics.csv")
    breakdown = pd.read_csv(RESULTS / "test-error-breakdown.csv")
    return config, test, val, metrics, dev, breakdown


def money_table(config, test, val, metrics):
    planned = config["planned_shop_visit_musd"]
    extra = planned * config["unscheduled_premium"] + config["disruption_per_failure_musd"]
    fixed = test.loc["fixed_schedule"]
    flights_fixed = fixed.total_cost_musd * 1000 / fixed.cost_per_cycle_kusd
    rows = []
    for model, row in test.iterrows():
        flights = row.total_cost_musd * 1000 / row.cost_per_cycle_kusd
        engines = row.engines
        # Exact split of the change in cost per flight versus the fixed schedule:
        # same failures but different flights flown (life), then extra failures.
        life = (planned * engines + extra * fixed.failures_in_service) * 1000 / flights - fixed.cost_per_cycle_kusd
        fail = extra * (row.failures_in_service - fixed.failures_in_service) * 1000 / flights
        delta = row.cost_per_cycle_kusd - fixed.cost_per_cycle_kusd
        assert abs(life + fail - delta) < 1e-9, model
        assert abs(planned * engines + extra * row.failures_in_service - row.total_cost_musd) < 1e-9, model
        v = val.loc[model] if model in val.index else None
        rows.append(dict(
            model=model, policy=LABELS[model], trigger_cycles=int(row.threshold_cycles),
            histories=int(engines), failures=int(row.failures_in_service),
            flights_flown=round(flights), life_used_pct=row["life_used_%"],
            mean_wasted_life_cycles=row.mean_wasted_life_cycles,
            total_cost_musd=row.total_cost_musd,
            unscheduled_extra_musd=extra * row.failures_in_service,
            cost_per_flight_kusd=row.cost_per_cycle_kusd,
            delta_per_flight_kusd=delta, delta_per_1000_flights_musd=delta,
            life_effect_kusd=life, failure_effect_kusd=fail,
            cost_vs_fixed_pct=row.cost_vs_fixed_pct,
            validation_cost_vs_fixed_pct=None if v is None else v.cost_vs_fixed_pct,
            validation_failures=None if v is None else int(v.failures_in_service),
            validation_histories=None if v is None else int(v.engines),
            median_warning_cycles=row.median_warning_cycles,
            test_rmse_cycles=metrics.rmse_cycles.get(model),
            test_late_rate_pct=None if model not in metrics.index else 100 * metrics.late_rate[model],
            critical_late_rate_pct=None if model not in metrics.index else 100 * metrics.critical_late_rate[model],
        ))
    return pd.DataFrame(rows).set_index("model"), extra, flights_fixed


def operator_illustration(money, config, removals=20):
    """Task 7 savings formula (02_value_and_savings.md §4) with test-scenario inputs."""
    planned = config["planned_shop_visit_musd"]
    extra = planned * config["unscheduled_premium"] + config["disruption_per_failure_musd"]
    fixed = money.loc["fixed_schedule"]
    p_fixed = fixed.failures / fixed.histories
    out = {}
    for model in ORDER[1:]:
        r = money.loc[model]
        lever1 = removals * (p_fixed - r.failures / r.histories) * extra
        lever2 = removals * planned * (1 - fixed.life_used_pct / r.life_used_pct)
        out[model] = dict(lever1=lever1, lever2=lever2, total=lever1 + lever2)
    return out


def criteria(money, metrics, dev, breakdown):
    """Task 7 success criteria S1–S6 (03_kpis_and_success_criteria.md §4)."""
    d = dev.set_index(["model", "split"])
    rows = []
    for model in (SELECTED, "linear_20"):
        name = LABELS[model]
        vr, tr = d.loc[(model, "validation")], metrics.loc[model]
        vm, tm = d.loc[("mean_rul", "validation")], metrics.loc["mean_rul"]
        va, ta = d.loc[("age_based", "validation")], metrics.loc["age_based"]
        s1v = 1 - vr.rmse_cycles / vm.rmse_cycles
        s1t = 1 - tr.rmse_cycles / tm.rmse_cycles
        rows.append((name, "S1", "RMSE ≥ 40 % below the constant-RUL baseline",
                     f"validation −{100*s1v:.1f} %, test −{100*s1t:.1f} %",
                     "Met" if min(s1v, s1t) >= 0.4 else "Not met"))
        v_ok = vr.rmse_cycles < va.rmse_cycles and vr.nasa_score_mean < va.nasa_score_mean
        t_ok = tr.rmse_cycles < ta.rmse_cycles and tr.nasa_score_mean < ta.nasa_score_mean
        rows.append((name, "S2", "RMSE and mean NASA score below the age baseline",
                     f"validation RMSE {vr.rmse_cycles:.2f} vs {va.rmse_cycles:.2f}, NASA {vr.nasa_score_mean:.2f} vs {va.nasa_score_mean:.2f}; "
                     f"test RMSE {tr.rmse_cycles:.2f} vs {ta.rmse_cycles:.2f}, NASA {tr.nasa_score_mean:.2f} vs {ta.nasa_score_mean:.2f}",
                     "Met" if v_ok and t_ok else ("Partly met" if v_ok or t_ok else "Not met")))
        vf = money.loc[model].validation_failures
        s3 = vf == 0 and vr.critical_late_rate <= 0.30
        rows.append((name, "S3", "0 validation failures and critical-zone late rate ≤ 30 %",
                     f"{vf}/{money.loc[model].validation_histories} failures, late rate {100*vr.critical_late_rate:.1f} %",
                     "Met" if s3 else ("Partly met" if vf == 0 else "Not met")))
        c = money.loc[model].cost_vs_fixed_pct
        rows.append((name, "S4", "Test cost per flight below the fixed schedule",
                     f"{c:+.1f} % with {money.loc[model].failures}/7 failures", "Met" if c < 0 else "Not met"))
        eng = breakdown[(breakdown.model == model) & (breakdown.dimension == "engine_id")]
        worst = eng.loc[eng.critical_mae_cycles.idxmax()]
        limit = 2 * tr.critical_mae_cycles
        rows.append((name, "S5", "No history with critical-zone MAE > 2× the average",
                     f"worst {worst.segment} {worst.critical_mae_cycles:.2f} vs limit {limit:.2f} cycles",
                     "Met" if worst.critical_mae_cycles <= limit else "Not met"))
        rows.append((name, "S6", "Regenerate results from versioned data and code in one command",
                     "Development, evaluation and figure generation run as separate commands.",
                     "Partly met"))
    return pd.DataFrame(rows, columns=["model", "id", "criterion", "evidence", "status"])


def hypotheses(money, metrics):
    m, lin, sel, fixed = money, money.loc["linear_20"], money.loc[SELECTED], money.loc["fixed_schedule"]
    best_rmse = metrics.rmse_cycles.idxmin()
    cost_best_rmse = m.loc[best_rmse].cost_per_flight_kusd
    rows = [
        ("H1", "An RUL-based booking policy is cheaper per flight than a fixed schedule, with zero failures (toy fleets: 16.7–19.1 % cheaper).",
         "Task 2 business case; Task 7 value & savings, results 1 and 4",
         f"Linear regression: {lin.cost_vs_fixed_pct:+.1f} %, {lin.failures}/7 failures. Selected Lifetime Ridge: {sel.cost_vs_fixed_pct:+.1f} %, {sel.failures}/7 failures.",
         "Partly supported"),
        ("H2", "Forecast accuracy and maintenance cost can rank policies differently.",
         "Task 7 value & savings, result 3; KPI file §1",
         f"{LABELS[best_rmse]} had the lowest test RMSE ({metrics.rmse_cycles[best_rmse]:.2f} cycles). "
         f"Its booking policy cost USD {cost_best_rmse:.2f} k per flight. "
         f"Linear regression cost USD {lin.cost_per_flight_kusd:.2f} k, the lowest in the scenario. "
         f"Constant RUL cost USD {m.loc['mean_rul'].cost_per_flight_kusd:.2f} k, the highest.",
         "Supported"),
        ("H3", "Late (optimistic) predictions near end of life are the expensive error.",
         "Task 7 KPI file §1 and S3",
         f"Critical-zone late rate: Lifetime Ridge {sel.critical_late_rate_pct:.1f} % → {sel.failures} failures; random forest {m.loc['forest_20'].critical_late_rate_pct:.1f} % → {m.loc['forest_20'].failures}; linear {lin.critical_late_rate_pct:.1f} % → {lin.failures}.",
         "Supported"),
        ("H4", "Forecast-based removal recovers engine life that a fixed schedule throws away.",
         "Task 7 value lever 2",
         f"Life used {fixed.life_used_pct:.1f} % (fixed) vs {lin.life_used_pct:.1f} % (linear); mean wasted life {fixed.mean_wasted_life_cycles:.1f} → {lin.mean_wasted_life_cycles:.1f} cycles.",
         "Supported"),
        ("H5", "With few engines, a trigger tuned on validation may not hold on new engines.",
         "Task 7 value & savings, result 5",
         f"Lifetime Ridge: {sel.validation_cost_vs_fixed_pct:+.1f} % and {sel.validation_failures}/{sel.validation_histories} failures on validation → {sel.cost_vs_fixed_pct:+.1f} % and {sel.failures}/7 on test.",
         "Supported (risk occurred)"),
    ]
    return pd.DataFrame(rows, columns=["id", "hypothesis", "source", "evidence", "status"])


MINUS = re.compile(r"(?<![\w\-./])-(?=\d)")


def typeset(text):
    """Use a true minus sign in visible text only (not in tags, attributes or URLs)."""
    return re.sub(r">([^<]*)<", lambda m: ">" + MINUS.sub("\u2212", m.group(1)) + "<", text)


# ------------------------------------------------------------------------- charts
def esc(text):
    return html.escape(str(text), quote=True)


def svg_open(w, h, title, desc):
    key = re.sub(r"\W+", "-", title.lower()).strip("-")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
            f'font-family="{FONT}" aria-labelledby="{key}-t {key}-d"><title id="{key}-t">{esc(title)}</title>'
            f'<desc id="{key}-d">{esc(desc)}</desc><rect width="{w}" height="{h}" fill="#ffffff"/>')


def bar(x0, x1, y, h, color, tip):
    left, width = min(x0, x1), abs(x1 - x0)
    return (f'<rect x="{left:.1f}" y="{y:.1f}" width="{max(width, 1):.1f}" height="{h}" rx="2" fill="{color}">'
            f'<title>{esc(tip)}</title></rect>')


def chart_cost(money):
    rows = ORDER[1:]
    w, h, left, right, top, step = 760, 300, 170, 92, 58, 52
    lo, hi = -30.0, 10.0
    sx = lambda v: left + (v - lo) / (hi - lo) * (w - left - right)
    s = [svg_open(w, h, "Cost per flight versus the fixed schedule",
                  "Bars show the held-out test change in scenario cost per flight for each policy; rings show validation.")]
    s.append(f'<text x="24" y="28" font-size="15" font-weight="700" fill="{INK}">Change in cost per flight vs the fixed schedule</text>')
    # legend
    s.append(f'<rect x="{w-330}" y="18" width="14" height="10" rx="2" fill="{SAVE}"/><rect x="{w-314}" y="18" width="14" height="10" rx="2" fill="{COST}"/>'
             f'<text x="{w-294}" y="27" font-size="11" fill="{MUTED}">Test, 7 histories</text>'
             f'<circle cx="{w-176}" cy="23" r="5" fill="#fff" stroke="{INK}" stroke-width="2"/>'
             f'<text x="{w-166}" y="27" font-size="11" fill="{MUTED}">Validation, 4 histories</text>'
             f'<text x="{w-16}" y="{top-14}" font-size="10" fill="{MUTED}" text-anchor="end">TEST</text>')
    for tick in range(-30, 11, 10):
        x = sx(tick)
        s.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top-8}" y2="{top + step*len(rows) - 14}" stroke="{GRID if tick else INK}" stroke-width="{1 if tick else 1.5}"/>')
        s.append(f'<text x="{x:.1f}" y="{top + step*len(rows)+2}" font-size="11" fill="{MUTED}" text-anchor="middle">{tick:+d} %</text>'.replace("+0 %", "0 %"))
    for i, model in enumerate(rows):
        r = money.loc[model]
        y = top + i * step
        v = r.cost_vs_fixed_pct
        color = SAVE if v < 0 else COST
        s.append(f'<text x="{left-14}" y="{y+16}" font-size="13" fill="{INK}" text-anchor="end">{esc(r.policy)}</text>')
        s.append(f'<text x="{left-14}" y="{y+31}" font-size="10.5" fill="{MUTED}" text-anchor="end">{r.failures}/7 failures</text>')
        s.append(bar(sx(0), sx(v), y + 6, 18, color,
                     f"{r.policy} test: {v:+.1f} % ({r.cost_per_flight_kusd:.2f} k USD/flight, {r.failures}/7 failures)"))
        s.append(f'<text x="{w-16}" y="{y+20}" font-size="13" font-weight="700" fill="{INK}" text-anchor="end">{v:+.1f} %</text>')
        vv = r.validation_cost_vs_fixed_pct
        s.append(f'<circle cx="{sx(vv):.1f}" cy="{y+15}" r="6" fill="#fff" stroke="{INK}" stroke-width="2">'
                 f'<title>{esc(r.policy)} validation: {vv:+.1f} % ({r.validation_failures}/4 failures)</title></circle>')
    s.append(f'<text x="24" y="{h-14}" font-size="10.5" fill="{MUTED}">Constant RUL is off the scale (+854.6 % test). Hypothetical costs: USD 2.0 M planned visit, +40 % and USD 0.25 M if unscheduled.</text>')
    return "".join(s) + "</svg>"


def chart_levers(money):
    rows = ORDER[1:]
    w, h, left, right, top, step = 760, 320, 170, 40, 78, 52
    lo, hi = -10.0, 8.0
    sx = lambda v: left + (v - lo) / (hi - lo) * (w - left - right)
    s = [svg_open(w, h, "Where the money moves",
                  "Change in scenario cost per flight split into the effect of extra flights flown and the effect of unscheduled removals.")]
    s.append(f'<text x="24" y="28" font-size="15" font-weight="700" fill="{INK}">Where the money moves, USD thousand per flight</text>')
    s.append(f'<rect x="24" y="42" width="14" height="10" rx="2" fill="{SAVE}"/><text x="44" y="51" font-size="11" fill="{MUTED}">Lever 2 · more flights per shop visit</text>'
             f'<rect x="260" y="42" width="14" height="10" rx="2" fill="{COST}"/><text x="280" y="51" font-size="11" fill="{MUTED}">Lever 1 · unscheduled removals vs fixed (right = more, left = fewer)</text>')
    for tick in range(-10, 9, 2):
        x = sx(tick)
        s.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top-8}" y2="{top + step*len(rows) - 14}" stroke="{GRID if tick else INK}" stroke-width="{1 if tick else 1.5}"/>')
        s.append(f'<text x="{x:.1f}" y="{top + step*len(rows)+2}" font-size="11" fill="{MUTED}" text-anchor="middle">{tick:+d}</text>'.replace("+0<", "0<"))
    for i, model in enumerate(rows):
        r = money.loc[model]
        y = top + i * step
        s.append(f'<text x="{left-14}" y="{y+16}" font-size="13" fill="{INK}" text-anchor="end">{esc(r.policy)}</text>')
        s.append(f'<text x="{left-14}" y="{y+31}" font-size="10.5" fill="{MUTED}" text-anchor="end">net {r.delta_per_flight_kusd:+.2f}</text>')
        neg = pos = 0.0
        for value, color, name in ((r.life_effect_kusd, SAVE, "Lever 2, flights flown"), (r.failure_effect_kusd, COST, "Lever 1, unscheduled removals")):
            start = neg if value < 0 else pos
            end = start + value
            if value < 0:
                neg = end - 0.06
            else:
                pos = end + 0.06
            s.append(bar(sx(start), sx(end), y + 6, 18, color, f"{r.policy} · {name}: {value:+.2f} k USD per flight"))
        nx = sx(r.delta_per_flight_kusd)
        s.append(f'<line x1="{nx:.1f}" x2="{nx:.1f}" y1="{y+1}" y2="{y+29}" stroke="{INK}" stroke-width="2.5"><title>{esc(r.policy)} net: {r.delta_per_flight_kusd:+.2f} k USD per flight</title></line>')
    s.append(f'<text x="24" y="{h-14}" font-size="10.5" fill="{MUTED}">Black tick = net change. Negative = cheaper than the fixed schedule (USD 34.92 k per flight). Sums are exact.</text>')
    return "".join(s) + "</svg>"


def chart_scatter(money):
    rows = ORDER[1:]
    w, h, left, right, top, bottom = 760, 320, 80, 40, 50, 58
    xlo, xhi, ylo, yhi = 10.0, 15.0, -25.0, 5.0
    sx = lambda v: left + (v - xlo) / (xhi - xlo) * (w - left - right)
    sy = lambda v: top + (yhi - v) / (yhi - ylo) * (h - top - bottom)
    s = [svg_open(w, h, "Accuracy versus money",
                  "Each model's held-out RMSE plotted against its policy's change in cost per flight.")]
    s.append(f'<text x="24" y="28" font-size="15" font-weight="700" fill="{INK}">Lower error did not mean lower cost</text>')
    for t in range(-25, 6, 5):
        y = sy(t)
        s.append(f'<line x1="{left}" x2="{w-right}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID if t else INK}" stroke-width="{1 if t else 1.5}"/>')
        s.append(f'<text x="{left-8}" y="{y+4:.1f}" font-size="11" fill="{MUTED}" text-anchor="end">{t:+d} %</text>'.replace("+0 %", "0 %"))
    for t in range(10, 16):
        x = sx(t)
        s.append(f'<text x="{x:.1f}" y="{h-bottom+18}" font-size="11" fill="{MUTED}" text-anchor="middle">{t}</text>')
    s.append(f'<text x="{(left+w-right)/2:.0f}" y="{h-14}" font-size="11" fill="{MUTED}" text-anchor="middle">Held-out RMSE, flight cycles (lower = more accurate)</text>')
    s.append(f'<text x="18" y="{(top+h-bottom)/2:.0f}" font-size="11" fill="{MUTED}" text-anchor="middle" transform="rotate(-90 18 {(top+h-bottom)/2:.0f})">Cost per flight vs fixed</text>')
    offsets = {"age_based": (12, 18, "start"), "linear_20": (12, 5, "start"), "forest_20": (-12, 24, "end"), SELECTED: (12, 5, "start")}
    for model in rows:
        r = money.loc[model]
        if pd.isna(r.test_rmse_cycles):
            continue
        x, y = sx(r.test_rmse_cycles), sy(r.cost_vs_fixed_pct)
        color = SAVE if r.cost_vs_fixed_pct < 0 else COST
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{color}" stroke="#fff" stroke-width="2"><title>{esc(r.policy)}: RMSE {r.test_rmse_cycles:.2f}, cost {r.cost_vs_fixed_pct:+.1f} %, {r.failures}/7 failures</title></circle>')
        dx, dy, anchor = offsets[model]
        s.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" font-size="12" fill="{INK}" text-anchor="{anchor}">{esc(r.policy)} · {r.failures}/7 failed</text>')
    return "".join(s) + "</svg>"


# ------------------------------------------------------------------------- text
def fmt_money(v, unit="M"):
    return f"USD {v:,.2f} {unit}"


def badge(status):
    cls = {"Supported": "ok", "Met": "ok", "Supported (risk occurred)": "warn",
           "Partly supported": "warn", "Partly met": "warn", "Not met": "bad"}.get(status, "warn")
    icon = {"ok": "✓", "warn": "◐", "bad": "✕"}[cls]
    return f'<span class="badge {cls}"><span aria-hidden="true">{icon}</span> {esc(status)}</span>'


def md_status(status):
    icon = {"Supported": "✅", "Met": "✅", "Not met": "❌"}.get(status, "🟡")
    return f"{icon} {status}"


def build(args):
    config, test, val, metrics, dev, breakdown = load()
    money, extra, flights_fixed = money_table(config, test, val, metrics)
    ops = operator_illustration(money, config)
    crit = criteria(money, metrics, dev, breakdown)
    hyp = hypotheses(money, metrics)

    FIGURES.mkdir(parents=True, exist_ok=True)
    charts = {
        "business-cost-change.svg": chart_cost(money),
        "business-levers.svg": chart_levers(money),
        "business-accuracy-vs-cost.svg": chart_scatter(money),
    }
    for name, svg in charts.items():
        charts[name] = typeset(svg)
        (FIGURES / name).write_text(charts[name] + "\n")

    out = money.reset_index()
    out.round(4).to_csv(RESULTS / "business-impact.csv", index=False)
    both = pd.concat([hyp.assign(kind="hypothesis", model="")[["kind", "id", "model", "hypothesis", "source", "evidence", "status"]]
                      .rename(columns={"hypothesis": "statement"}),
                      crit.assign(kind="success criterion", source="Task 7 KPIs and success criteria §4")
                      .rename(columns={"criterion": "statement"})[["kind", "id", "model", "statement", "source", "evidence", "status"]]])
    both.to_csv(RESULTS / "business-hypotheses.csv", index=False)

    fixed, lin, sel, age, forest = (money.loc[k] for k in ("fixed_schedule", "linear_20", SELECTED, "age_based", "forest_20"))
    lin_save = -lin.delta_per_flight_kusd
    sel_cost = sel.delta_per_flight_kusd
    write_html(money, crit, hyp, ops, charts, fixed, lin, sel, extra, config)
    write_md(money, crit, hyp, ops, fixed, lin, sel, extra, config, lin_save, sel_cost)
    print("Wrote business.html, docs/14-task9-business-impact.md, 2 CSVs and 3 SVGs")


def policy_rows_html(money):
    rows = []
    for model in ORDER + ["mean_rul"]:
        r = money.loc[model]
        cls = "save" if r.cost_vs_fixed_pct < 0 else ("cost" if r.cost_vs_fixed_pct > 0 else "")
        rows.append(
            f'<tr{" class=selected" if model == SELECTED else ""}><th scope="row">{esc(r.policy)}{" <small>selected model</small>" if model == SELECTED else ""}</th>'
            f'<td>{r.trigger_cycles}</td><td>{r.failures}/7</td><td>{r.life_used_pct:.1f} %</td>'
            f'<td>{r.total_cost_musd:.2f}</td><td>{r.unscheduled_extra_musd:.2f}</td><td>{r.cost_per_flight_kusd:.2f}</td>'
            f'<td class="{cls}">{"Reference" if model == "fixed_schedule" else f"{r.cost_vs_fixed_pct:+.1f} %"}</td></tr>')
    return "\n".join(rows)


def cost_example(money):
    """Use the same worked example in the web and written reports."""
    constant = money.loc["mean_rul"]
    linear = money.loc["linear_20"]
    return (
        f"The simplest forecast always predicts the same remaining useful life (Constant RUL). "
        f"It books every engine after the first flight. That plan and linear regression "
        f"both spend ${linear.total_cost_musd:g} million on {linear.histories} planned visits. "
        f"The difference is how much flying we get for that money. "
        f"The constant forecast gives us {constant.flights_flown} flights in all, "
        f"or ${constant.cost_per_flight_kusd * 1000:,.0f} per flight. "
        f"Linear regression gives us {linear.flights_flown} flights, "
        f"or ${linear.cost_per_flight_kusd * 1000:,.0f} per flight."
    )


def write_html(money, crit, hyp, ops, charts, fixed, lin, sel, extra, config):
    hyp_rows = "\n".join(
        f'<tr><th scope="row">{h.id}</th><td>{esc(h.hypothesis)}<small>{esc(h.source)}</small></td><td>{esc(h.evidence)}</td><td>{badge(h.status)}</td></tr>'
        for h in hyp.itertuples())
    crit_rows = []
    for c in crit[crit.model == LABELS[SELECTED]].itertuples():
        other = crit[(crit.model == LABELS["linear_20"]) & (crit.id == c.id)].iloc[0]
        crit_rows.append(f'<tr><th scope="row">{c.id}</th><td>{esc(c.criterion)}</td>'
                         f'<td>{badge(c.status)}<small>{esc(c.evidence)}</small></td>'
                         f'<td>{badge(other.status)}<small>{esc(other.evidence)}</small></td></tr>')
    op_rows = "\n".join(
        f'<tr><th scope="row">{esc(LABELS[m])}</th><td>{o["lever1"]:+.1f}</td><td>{o["lever2"]:+.1f}</td>'
        f'<td class="{"save" if o["total"] > 0 else "cost"}"><strong>{o["total"]:+.1f}</strong></td></tr>'
        for m, o in ops.items())
    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="GR05 Task 9: what the trained engine-life models save, cost and change in a simulated maintenance-booking scenario, compared with the business case.">
  <meta name="theme-color" content="#eeede7">
  <title>GR05 — Business impact (Task 9)</title>
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="assets/site.css">
  <link rel="stylesheet" href="assets/business.css">
</head>
<body class="business">
  <a class="skip-link" href="#main">Skip to content</a>
  <!-- Generated by scripts/build_task9_business_page.py from reports/results/task9; edit the script, not this file. -->
  <header class="site-header wrap">
    <a class="wordmark" href="./" aria-label="GR05 home"><span class="brand-icon" aria-hidden="true">✳</span> GR05<span class="wordmark-detail"> / INDUSTRIAL ANALYTICS</span></a>
    <nav aria-label="Main navigation">
      <a href="progress.html">Progress</a>
      <a href="index.html#findings">Results</a>
      <a href="business.html" aria-current="page">Business impact</a>
      <a class="repo-link" href="https://github.com/Cukowski/GR05-Predictive-Maintenance">GitHub <span aria-hidden="true">↗</span></a>
    </nav>
  </header>

  <main id="main">
    <section class="biz-hero wrap" aria-labelledby="hero-title">
      <p class="eyebrow">TASK 9 · MAINTENANCE COSTS · SIMULATION</p>
      <h1 id="hero-title">What does timing cost?</h1>
      <p class="hero-description">Take an engine out early and you pay for a workshop visit after fewer flights. Leave it too late and an emergency visit costs extra. Which plan costs less per flight?</p>
      <p class="source-note">We replayed seven simulated engine histories with hypothetical prices in US dollars. A planned visit costs ${config['planned_shop_visit_musd']:g} million. An unplanned visit costs an extra ${extra:.2f} million, including disruption.</p>
      <a class="text-link" href="index.html#project">Try the booking decision for engine 11</a>
    </section>

    <div class="spec-strip">
      <dl class="wrap spec-grid biz-kpis">
        <div><dt>FIXED SCHEDULE</dt><dd>${fixed.cost_per_flight_kusd * 1000:,.0f}<small>per flight · {fixed.failures} unplanned visit</small></dd></div>
        <div><dt>LINEAR REGRESSION</dt><dd class="save">${lin.cost_per_flight_kusd * 1000:,.0f}<small>per flight · {lin.failures} unplanned visits</small></dd></div>
        <div><dt>LIFETIME RIDGE</dt><dd class="cost">${sel.cost_per_flight_kusd * 1000:,.0f}<small>per flight · {sel.failures} unplanned visits</small></dd></div>
      </dl>
    </div>

    <section class="section wrap" aria-labelledby="s1">
      <div class="section-label"><span>THE COMPARISON</span><span>SEVEN TEST HISTORIES</span></div>
      <div class="section-heading"><h2 id="s1">Can a forecast beat a fixed schedule?</h2><p>Our fixed plan sends every engine to the workshop after {fixed.trigger_cycles} flights. This was the longest interval that worked for every engine we learned from. We then tried it on seven different histories.</p></div>
      <div class="findings-grid">
        <article><span class="finding-number save">{abs(lin.cost_vs_fixed_pct):.1f}% less</span><h3>Linear regression</h3>
          <p>This method estimates flights left directly. It got every engine to the workshop in time and allowed {lin.flights_flown} flights, compared with {fixed.flights_flown} on the fixed schedule.</p></article>
        <article><span class="finding-number">{sel.cost_vs_fixed_pct:.1f}% more</span><h3>Lifetime Ridge</h3>
          <p>This method estimates total life and subtracts flights already flown. It gave too little warning or none at all on {sel.failures} of {sel.histories} histories. The unplanned visits added ${sel.unscheduled_extra_musd:.2f} million.</p></article>
        <article><span class="finding-number">{sel.validation_failures} of {sel.validation_histories}</span><h3>Missed visits in the earlier trial</h3>
          <p>Lifetime Ridge looked promising on the four engines we used to choose the rules. It cost {abs(sel.validation_cost_vs_fixed_pct):.1f}% less per flight there. Testing the same rules on different engines changed the picture.</p></article>
      </div>
      <figure class="chart">{charts['business-cost-change.svg']}
        <figcaption>Bars show the final test and rings show the earlier trial (validation). Values below zero mean the plan cost less per flight than the fixed schedule. <a href="reports/results/task9/business-impact.csv">Download the comparison</a></figcaption></figure>
    </section>

    <section class="progress-section" aria-labelledby="s2">
      <div class="wrap section">
        <div class="section-label"><span>THE CALCULATION</span><span>ONE VISIT PER ENGINE</span></div>
        <div class="section-heading"><h2 id="s2">Why count the flights?</h2><p>Divide the total cost of all visits by the number of flights the engines actually complete under that plan. Once an engine leaves service, we stop counting its flights.</p></div>
        <p class="source-note">{cost_example(money)}</p>
        <figure class="chart">{charts['business-levers.svg']}
          <figcaption>The life effect shows what changes when we vary the number of flights but keep the fixed plan’s failure count. The failure effect shows how much the extra or avoided unplanned visits change the bill.</figcaption></figure>
        <p class="table-key">One cycle means one flight. The fixed schedule gives the flight of removal. For forecasts, the trigger is the estimated number of flights left that prompts a booking. A failure means the engine reached its simulated limit before or at the planned visit, or never received a warning.</p>
        <div class="table-scroll"><table class="data">
          <caption>Held-out planning scenario, seven histories. Costs in USD millions unless stated.</caption>
          <thead><tr><th scope="col">Policy</th><th scope="col">Trigger, cycles</th><th scope="col">Failures</th><th scope="col">Life used</th><th scope="col">Total cost</th><th scope="col">Of which unscheduled extra</th><th scope="col">USD k / flight</th><th scope="col">vs fixed</th></tr></thead>
          <tbody>
{policy_rows_html(money)}
          </tbody></table></div>
      </div>
    </section>

    <section class="section wrap" aria-labelledby="s3">
      <div class="section-label"><span>03 / FORECAST ERROR AND COST</span><span>HELD-OUT TEST</span></div>
      <div class="section-heading"><h2 id="s3">Why did a better score<br>cost more?</h2><p>Our error score (RMSE) counts mistakes on every flight and gives extra weight to large ones. Lifetime Ridge scored best, yet it guessed too many flights remained {sel.test_late_rate_pct:.1f}% of the time. A late warning can leave less than the {config['lead_time_cycles']} flights needed to arrange a visit.</p></div>
      <figure class="chart">{charts['business-accuracy-vs-cost.svg']}
        <figcaption>Further left means a lower error score. Lower down means lower cost per flight. The constant forecast falls outside the chart, with a score of {money.loc['mean_rul'].test_rmse_cycles:.2f} and a {money.loc['mean_rul'].cost_vs_fixed_pct:.1f}% cost increase.</figcaption></figure>
    </section>

    <section class="progress-section" aria-labelledby="s4">
      <div class="wrap section">
        <div class="section-label"><span>04 / BUSINESS CASE VS EVIDENCE</span><span>TASKS 2 AND 7 → TASK 9</span></div>
        <div class="section-heading"><h2 id="s4">Did our idea work?</h2><p>We hoped to use more of each engine’s life and spend less per flight without missing a visit. Only linear regression met all three goals in this small test.</p></div>
        <details class="score-explainer">
          <summary>Check our original expectations and scoring criteria</summary>
        <div class="table-scroll"><table class="data checks">
          <caption>Hypotheses from the business case and Task 7 design, checked on the held-out test.</caption>
          <thead><tr><th scope="col">#</th><th scope="col">What we expected</th><th scope="col">What we observed</th><th scope="col">Verdict</th></tr></thead>
          <tbody>
{hyp_rows}
          </tbody></table></div>
        <div class="table-scroll"><table class="data checks">
          <caption>Team-proposed criteria S1–S6. S4 uses the 62-cycle Task 9 reference. S6 calls for a single reproduction command.</caption>
          <thead><tr><th scope="col">#</th><th scope="col">Criterion</th><th scope="col">Lifetime Ridge (selected)</th><th scope="col">Linear regression</th></tr></thead>
          <tbody>
{chr(10).join(crit_rows)}
          </tbody></table></div>
        </details>
      </div>
    </section>

    <section class="section wrap" aria-labelledby="s5">
      <div class="section-label"><span>05 / SCALING THE SCENARIO</span><span>ILLUSTRATION ONLY</span></div>
      <div class="section-heading"><h2 id="s5">What if a fleet needed<br>20 visits a year?</h2><p>Suppose the same pattern held for a larger fleet. We used the Task 7 formula to estimate how much it might save each year compared with the fixed schedule. A negative total means higher costs.</p></div>
      <div class="table-scroll"><table class="data narrow">
        <caption>Illustrative savings in millions of US dollars per year</caption>
        <thead><tr><th scope="col">Plan</th><th scope="col">Avoiding emergencies</th><th scope="col">Fewer visits for the same flying</th><th scope="col">Total</th></tr></thead>
        <tbody>
{op_rows}
        </tbody></table></div>
      <p class="source-note">The annual illustration estimates failure savings and fewer visits separately. The failure calculation holds removal volume at 20, so their interaction is outside the estimate. Each failure rate comes from seven histories.</p>
    </section>

    <section class="progress-section" aria-labelledby="s6">
      <div class="wrap section">
        <div class="section-label"><span>06 / VERDICT &amp; NEXT STEP</span><span>CRISP-DM EVALUATION</span></div>
        <div class="section-heading"><h2 id="s6">What would we test next?</h2><p>Linear regression cost the least per flight and missed no visits here. We need a fresh set of engines to find out whether that result holds elsewhere.</p></div>
        <ol class="flight-plan">
          <li class="complete"><span class="step-state">KEEP</span><h3>Count missed visits</h3><p>Show how much warning planners get and what each visit costs alongside the forecast errors.</p></li>
          <li class="current"><span class="step-state">CHANGE</span><h3>Choose the rules first</h3><p>Decide in advance how costs and late warnings near the end of engine life should affect our choice of model.</p></li>
          <li class="current"><span class="step-state">TEST</span><h3>Allow extra time</h3><p>Try earlier bookings and more cautious estimates. Check how many useful flights we give up in return.</p></li>
          <li><span class="step-state">NEED</span><h3>Check real prices</h3><p>Actual savings depend on workshop bills, disruption costs and how long it takes to arrange a visit.</p></li>
        </ol>
      </div>
    </section>

    <section class="section wrap sources" aria-labelledby="s7">
      <div class="section-label"><span>07 / EVIDENCE &amp; SOURCES</span><span>TRACEABLE</span></div>
      <h2 id="s7" class="small-h2">Evidence and sources</h2>
      <ul>
        <li>Scenario results: <a href="reports/results/task9/test-policy.csv">test-policy.csv</a>, <a href="reports/results/task9/validation-policy.csv">validation-policy.csv</a>, <a href="reports/results/task9/test-metrics.csv">test-metrics.csv</a>; derived tables <a href="reports/results/task9/business-impact.csv">business-impact.csv</a> and <a href="reports/results/task9/business-hypotheses.csv">business-hypotheses.csv</a>; assumptions in <a href="config/modeling.json">config/modeling.json</a>.</li>
        <li>Reports: <a href="docs/14-task9-business-impact.md">Task 9 business impact</a>, <a href="docs/12-task9-test-evaluation.md">held-out test evaluation</a>, <a href="docs/13-task9-evaluation-and-enhancement.md">final evaluation</a>, <a href="docs/02-business-case.md">business case</a>, <a href="denzel-task7/02_business_case/02_value_and_savings.md">Task 7 value and savings</a>, <a href="denzel-task7/02_business_case/03_kpis_and_success_criteria.md">Task 7 KPIs</a>.</li>
        <li>Cost assumptions: unscheduled removals reported 30–50 % dearer than planned (<a href="https://aircargoweek.com/the-real-cost-of-aog/">Air Cargo Week, The real cost of AOG</a>); narrow-body performance-restoration shop visits USD 0.5–1.5 M excl. LLPs (<a href="https://aircargoweek.com/the-true-cost-of-engine-maintenance/">Air Cargo Week, 2026</a>); engine maintenance about 50 % of USD 104 bn MRO spend in 2024 (<a href="https://www.iata.org/contentassets/8437020db31a4717b70677d9b06b1a45/fy2024-mcx-report_public.pdf">IATA MCX FY2024, 2026</a>). Disruption cost is illustrative.</li>
        <li>Dataset: Arias Chao, Kulkarni, Goebel &amp; Fink (2021), <a href="https://doi.org/10.3390/data6010005">Data 6(1), 5</a>. Cost-sensitive model selection: Spiegel et al. (2018), <a href="https://arxiv.org/abs/1809.10979">arXiv:1809.10979</a>. Full register: <a href="docs/references.md">references</a>.</li>
        <li>Reproduce: <code>python scripts/build_task9_business_page.py</code> (reads saved results; refits nothing).</li>
      </ul>
      <p class="source-note">Claude (Anthropic) assisted Denzel with this page, its charts, the report and the reference check. OpenAI Codex assisted with the integration review and wording corrections. The team is responsible for reviewing the interpretation and wording. <a href="docs/ai-use-log.md">AI assistance log</a></p>
    </section>
  </main>

  <footer class="wrap site-footer"><a class="wordmark" href="./">GR05 <span class="wordmark-detail">/ PREDICTIVE MAINTENANCE</span></a><p>Updated <time datetime="2026-12-17">17 December 2026</time></p><a href="https://github.com/Cukowski/GR05-Predictive-Maintenance">Follow the research <span aria-hidden="true">↗</span></a></footer>
</body>
</html>
"""
    (ROOT / "business.html").write_text(typeset(page))


def write_md(money, crit, hyp, ops, fixed, lin, sel, extra, config, lin_save, sel_cost):
    policy = ["| Policy | Trigger, cycles | Failures | Life used | Total cost, USD M | Unscheduled extra, USD M | USD k / flight | vs fixed |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for model in ORDER + ["mean_rul"]:
        r = money.loc[model]
        name = f"**{r.policy}** (selected)" if model == SELECTED else r.policy
        vs = "Reference" if model == "fixed_schedule" else f"{r.cost_vs_fixed_pct:+.1f} %"
        policy.append(f"| {name} | {r.trigger_cycles} | {r.failures}/7 | {r.life_used_pct:.1f} % | {r.total_cost_musd:.2f} | {r.unscheduled_extra_musd:.2f} | {r.cost_per_flight_kusd:.2f} | {vs} |")
    levers = ["| Policy | Life effect | Failure effect | Net, USD k / flight |", "|---|---:|---:|---:|"]
    for model in ORDER[1:]:
        r = money.loc[model]
        levers.append(f"| {r.policy} | {r.life_effect_kusd:+.2f} | {r.failure_effect_kusd:+.2f} | **{r.delta_per_flight_kusd:+.2f}** |")
    hyp_md = ["| # | What we expected | Source | What we observed | Verdict |", "|---|---|---|---|---|"]
    hyp_md += [f"| {h.id} | {h.hypothesis} | {h.source} | {h.evidence} | {md_status(h.status)} |" for h in hyp.itertuples()]
    crit_md = ["| # | Criterion | Lifetime Ridge (selected) | Linear regression |", "|---|---|---|---|"]
    for c in crit[crit.model == LABELS[SELECTED]].itertuples():
        o = crit[(crit.model == LABELS["linear_20"]) & (crit.id == c.id)].iloc[0]
        crit_md.append(f"| {c.id} | {c.criterion} | {md_status(c.status)}: {c.evidence} | {md_status(o.status)}: {o.evidence} |")
    ops_md = ["| Policy | Lever 1, avoided unscheduled removals | Lever 2, fewer shop visits | Total, USD M / year |", "|---|---:|---:|---:|"]
    ops_md += [f"| {LABELS[m]} | {o['lever1']:+.1f} | {o['lever2']:+.1f} | **{o['total']:+.1f}** |" for m, o in ops.items()]
    nl = "\n"
    text = f"""# Task 9 — Business impact of the evaluated models

**GR05 · Industrial Analytics · HFU · 3 December 2026**<br>
**Prepared by:** Denzel Gregory Pragassa, for team review with Selçuk Ata Aksoy · Web view: [business.html](../business.html)

**When should we book a workshop visit?** Booking too early gives up flights the engine could still complete. Booking too late can mean paying for an unplanned visit. We replayed seven simulated engine histories to see which plan cost least per flight. The [report script](../scripts/build_task9_business_page.py) uses the forecasts and booking rules saved in Task 9.

> **Scenario assumptions.** Arranging a visit takes {config['lead_time_cycles']} flights. A planned visit costs USD {config['planned_shop_visit_musd']:.1f} million. An unplanned visit costs {100*config['unscheduled_premium']:.0f}% more plus USD {config['disruption_per_failure_musd']:.2f} million for disruption. These [hypothetical prices](../config/modeling.json) let us compare plans. Actual airline savings remain unknown.

## 1. How the forecasts compare with a fixed schedule

| | Policy | Result vs fixed schedule |
|---|---|---|
| **Saved** | Linear regression | **−USD {lin_save:.2f} k per flight ({lin.cost_vs_fixed_pct:+.1f} %)**, {lin.failures}/7 failures, {lin.life_used_pct:.1f} % of life used. About USD {lin_save:.1f} M less per 1,000 flights in the scenario. |
| **Extra cost** | Lifetime Ridge (selected on accuracy) | **+USD {sel_cost:.2f} k per flight ({sel.cost_vs_fixed_pct:+.1f} %)**, {sel.failures}/7 failures. Unscheduled removals added USD {sel.unscheduled_extra_musd:.2f} M. |
| **Changed** | Lifetime Ridge, validation → test | {sel.validation_cost_vs_fixed_pct:+.1f} % with {sel.validation_failures}/4 failures → {sel.cost_vs_fixed_pct:+.1f} % with {sel.failures}/7 failures. |

The reference schedules removal after {fixed.trigger_cycles} flights, the longest interval with zero simulated failures on the training histories. On test it cost USD {fixed.cost_per_flight_kusd:.2f} k per flight, with {fixed.failures}/7 failures and {fixed.life_used_pct:.1f} % of life used. The earlier toy fleet used its own fixed interval.

![Change in cost per flight versus the fixed schedule](../reports/figures/task9/business-cost-change.svg)

## 2. Why we count the flights

We divide total spending on visits by the number of flights completed before removal. We score forecasts on the full histories, but a plan stops using an engine once it goes to the workshop.

{cost_example(money)}

The **life effect** measures how cost per flight changes with the number of flights, keeping the fixed schedule’s failure count. The **failure effect** accounts for the change in unplanned visits at USD {extra:.2f} million extra each.

{nl.join(levers)}

![Where the money moves](../reports/figures/task9/business-levers.svg)

{nl.join(policy)}

## 3. Forecast error and booking cost

Lifetime Ridge had the lowest held-out RMSE ({sel.test_rmse_cycles:.2f} cycles). It overestimated remaining life on {sel.test_late_rate_pct:.1f} % of test flights, including {sel.critical_late_rate_pct:.1f} % of flights within 20 cycles of simulated end of life. Linear regression had a higher RMSE ({lin.test_rmse_cycles:.2f}) and a lower rate of overestimation near end of life ({lin.critical_late_rate_pct:.1f} %). The booking results also depend on each frozen trigger and the five-flight lead time. [Held-out test evaluation](12-task9-test-evaluation.md)

![Accuracy versus cost](../reports/figures/task9/business-accuracy-vs-cost.svg)

## 4. Where we stand against the business case

{nl.join(hyp_md)}

These are team-proposed criteria. S4 uses the 62-cycle Task 9 reference. S6 calls for a single reproduction command. [Task 7 criteria](../denzel-task7/02_business_case/03_kpis_and_success_criteria.md)

{nl.join(crit_md)}

**Summary.** Linear regression reduced simulated cost per flight by {abs(lin.cost_vs_fixed_pct):.1f} % against the Task 9 schedule with zero failures. This is directionally consistent with the earlier toy scenarios, which used different fleets and booking rules. The result supports testing the linear policy on an independent fleet.

## 5. Scaling the scenario (illustration only)

The Task 7 savings formula ([value and savings §4](../denzel-task7/02_business_case/02_value_and_savings.md)) with the test-scenario failure rates and life used, for a hypothetical operator with 20 removals a year and USD 2.0 M shop visits. Positive = saving per year versus the fixed schedule.

{nl.join(ops_md)}

This illustration estimates the two effects separately. The failure savings hold removal volume at 20, so the interaction between fewer visits and the failure premium is outside the estimate. Each failure rate comes from seven histories.

## 6. Verdict and next step

For the next modeling cycle, define selection criteria for near-end overestimation, simulated failures, cost and RMSE. Evaluate a lower-quantile lifetime estimate and a larger booking buffer on an independent fleet. Operator cost and lead-time records would be needed to estimate actual savings. [Final evaluation](13-task9-evaluation-and-enhancement.md)

## Data and sources

- Derived tables: [business-impact.csv](../reports/results/task9/business-impact.csv), [business-hypotheses.csv](../reports/results/task9/business-hypotheses.csv). Inputs: [test-policy.csv](../reports/results/task9/test-policy.csv), [validation-policy.csv](../reports/results/task9/validation-policy.csv), [test-metrics.csv](../reports/results/task9/test-metrics.csv), [development-metrics.csv](../reports/results/task9/development-metrics.csv), [test-error-breakdown.csv](../reports/results/task9/test-error-breakdown.csv).
- Air Cargo Week (2025). [The real cost of AOG](https://aircargoweek.com/the-real-cost-of-aog/) — unplanned removals 30–50 % dearer than planned.
- Air Cargo Week (20 March 2026). [The true cost of engine maintenance](https://aircargoweek.com/the-true-cost-of-engine-maintenance/) — narrow-body performance-restoration shop visit USD 0.5–1.5 M excl. LLPs.
- IATA (January 2026). [Maintenance Cost data eXchange (MCX) — Executive Report, FY2024 Data, public version](https://www.iata.org/contentassets/8437020db31a4717b70677d9b06b1a45/fy2024-mcx-report_public.pdf) — USD 104 bn MRO spend in 2024; engines about 50 %.
- Spiegel, S., Mueller, F., Weismann, D., & Bird, J. (2018). [Cost-sensitive learning for predictive maintenance](https://arxiv.org/abs/1809.10979). arXiv:1809.10979.
- Arias Chao, M., Kulkarni, C., Goebel, K., & Fink, O. (2021). [Aircraft engine run-to-failure dataset under real flight conditions for prognostics and diagnostics](https://doi.org/10.3390/data6010005). *Data*, 6(1), 5.
- Full register: [references.md](references.md).

## AI-use declaration

Claude (Anthropic) assisted Denzel with this report, the web page, charts, generator and reference check. OpenAI Codex assisted with the integration review and wording corrections related to the saved Task 9 evidence. The team is responsible for reviewing the interpretation and submitted wording. [AI assistance log](ai-use-log.md)
"""
    text = "\n".join(MINUS.sub("\u2212", line) if "|" in line or not line.startswith(("[", "!")) else line
                     for line in text.split("\n"))
    (ROOT / "docs/14-task9-business-impact.md").write_text(text)


if __name__ == "__main__":
    build(argparse.ArgumentParser(description=__doc__).parse_args())
