"""GR05 milestone Python code for Industrial Analytics, HFU, WS 2026/27.

Authors: Selçuk Ata Aksoy and Denzel Gregory Pragassa.
Dataset: NASA N-CMAPSS (DS01-005 and DS02-006).
Source: https://www.kaggle.com/datasets/bishals098/nasa-cmapss-2-engine-degradation
Dataset paper: https://doi.org/10.3390/data6010005
Project and AI use log: https://github.com/Cukowski/GR05-Predictive-Maintenance

This standalone export contains the milestone code for Tasks 3–5. It checks
the inputs, prepares model-ready flight data and runs descriptive analysis.
Regression training and evaluation are planned for the next phase.

Use Python 3.12. Install numpy, pandas, h5py, matplotlib, scikit-learn, joblib
and tzdata in your environment. Place the two HDF5 files in data/raw, or pass
the directory containing them.

    python WS2026_27_IBS6_IA_GR05_Aksoy_Pragassa_MilestonePresentation.py --data-dir data/raw

Tables, figures and versioned preprocessing are saved to GR05-milestone-output
by default. Use --output-dir to change that location. Raw HDF5 files are
opened read-only.
"""

import argparse
import hashlib
import importlib.metadata
import json
import platform
import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import h5py
import joblib
import matplotlib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

matplotlib.use('Agg')
import matplotlib.pyplot as plt


# Preprocessing policy


PREPROCESSING_CONFIG = {
  "schema_version": "task4-v1",
  "files": ["N-CMAPSS_DS01-005.h5", "N-CMAPSS_DS02-006.h5"],
  "prediction_point": "end_of_completed_flight",
  "chunk_rows": 100000,
  "validation_unit_ids": [5, 6, 18],
  "cross_dataset_grouping": "conservatively_link_equal_unit_ids",
  "excluded_sensor": "P2",
  "excluded_sensor_reason": "Keep the existing 17-channel preparation representation stable. P2 is now confirmed by journal Table 5; adding it is a separate feature experiment.",
  "rolling_window_flights": 3,
  "numeric_imputation": "training_median_with_missing_indicators",
  "scaling": "training_standard_score_ddof_0",
  "categorical_predictors": ["dataset"],
  "outlier_policy": "retain_finite_values_no_IQR_deletion"
}


# Task 3 helpers — data audit and metadata


GROUPS = ('W', 'X_s', 'X_v', 'T', 'Y', 'A')
PREDICTORS = ('W', 'X_s')
PARTITIONS = ('dev', 'test')

# Definitions from the supplied 2020 dataset description, Tables 1–4.
# P2 is absent from that older table; the 2021 journal Table 5 confirms it.
DEFINITIONS = {
    'alt': ('Altitude', 'ft', 'ratio'),
    'Mach': ('Flight Mach number', 'dimensionless', 'ratio'),
    'TRA': ('Throttle-resolver angle', '%', 'ratio'),
    'T2': ('Total temperature at fan inlet', '°R (Rankine)', 'ratio'),
    'T24': ('Total temperature at LPC outlet', '°R (Rankine)', 'ratio'),
    'T30': ('Total temperature at HPC outlet', '°R (Rankine)', 'ratio'),
    'T48': ('Total temperature at HPT outlet', '°R (Rankine)', 'ratio'),
    'T50': ('Total temperature at LPT outlet', '°R (Rankine)', 'ratio'),
    'P15': ('Total pressure in bypass duct', 'psia', 'ratio'),
    'P2': ('Total pressure at fan inlet (2021 journal Table 5)', 'psia', 'ratio'),
    'P21': ('Total pressure at fan outlet', 'psia', 'ratio'),
    'P24': ('Total pressure at LPC outlet', 'psia', 'ratio'),
    'Ps30': ('Static pressure at HPC outlet', 'psia', 'ratio'),
    'P40': ('Total pressure at burner outlet', 'psia', 'ratio'),
    'P50': ('Total pressure at LPT outlet', 'psia', 'ratio'),
    'Nf': ('Physical fan speed', 'rpm', 'ratio'),
    'Nc': ('Physical core speed', 'rpm', 'ratio'),
    'Wf': ('Fuel flow', 'lb/s (source: pps)', 'ratio'),
    'T40': ('Total temperature at burner outlet', '°R (Rankine)', 'ratio'),
    'P30': ('Total pressure at HPC outlet', 'psia', 'ratio'),
    'P45': ('Total pressure at HPT outlet', 'psia', 'ratio'),
    'W21': ('Fan flow', 'lb/s (source: pps)', 'ratio'),
    'W22': ('Flow out of LPC', 'lbm/s', 'ratio'),
    'W25': ('Flow into HPC', 'lbm/s', 'ratio'),
    'W31': ('HPT coolant bleed', 'lbm/s', 'ratio'),
    'W32': ('HPT coolant bleed', 'lbm/s', 'ratio'),
    'W48': ('Flow out of HPT', 'lbm/s', 'ratio'),
    'W50': ('Flow out of LPT', 'lbm/s', 'ratio'),
    'SmFan': ('Fan stall margin', 'dimensionless', 'continuous'),
    'SmLPC': ('LPC stall margin', 'dimensionless', 'continuous'),
    'SmHPC': ('HPC stall margin', 'dimensionless', 'continuous'),
    'phi': ('Ratio of fuel flow to Ps30', 'pps/psi', 'ratio'),
    'RUL': ('Remaining useful life until simulated end-of-life', 'flight cycles', 'discrete ratio; target'),
    'unit': ('Engine identifier; unique only within a dataset', 'identifier', 'nominal'),
    'cycle': ('Flight-cycle index within an engine history', 'flight cycle', 'ordered index'),
    'Fc': ('Flight class: 1 short, 2 medium, 3 long', 'class code', 'ordinal category'),
    'hs': ('Health state: 1 healthy, 0 degraded (example notebook interpretation)', 'binary code', 'nominal category'),
}


def column_names(hdf, group):
    if group == 'Y':
        return ['RUL']
    return [x.decode('utf-8') if isinstance(x, bytes) else str(x) for x in hdf[group + '_var'][:]]


def file_inventory(paths):
    """Inspect HDF5 metadata without materializing the large arrays."""
    records = []
    for path in paths:
        with h5py.File(path, 'r') as hdf:
            for name, array in hdf.items():
                records.append(dict(dataset=path.stem.split('_')[1].split('-')[0], file=path.name,
                                    file_bytes=path.stat().st_size, array=name,
                                    shape=str(array.shape), rows=array.shape[0],
                                    columns=array.shape[1] if array.ndim == 2 else 1,
                                    dtype=str(array.dtype), array_bytes=array.nbytes))
    return pd.DataFrame(records)


def feature_dictionary(path):
    records = []
    with h5py.File(path, 'r') as hdf:
        for group in GROUPS:
            for name in column_names(hdf, group):
                if group == 'T':
                    component, kind, _ = name.split('_')
                    description = f'{component} {"efficiency" if kind == "eff" else "flow"} modifier (simulator health parameter)'
                    unit, scale = 'modifier', 'continuous'
                else:
                    description, unit, scale = DEFINITIONS[name]
                role = ('candidate predictor' if group in PREDICTORS else
                        'target; never a predictor' if group == 'Y' else
                        'simulator-only; exclude from baseline' if group in ('T', 'X_v') else
                        'grouping/diagnostic metadata; exclude from baseline')
                scale_info = measurement_scale(name, group)
                records.append(dict(group=group, feature=name, dtype=str(hdf[group + '_dev'].dtype),
                                    description=description, unit=unit, role=role, **scale_info))
    return pd.DataFrame(records)


def measurement_scale(name, group):
    """Domain overrides, following the lecturer's scales/example notebook.

    Discrete/continuous and nominal/ordinal/interval/ratio are separate axes.
    Do not infer nominal from high uniqueness or ratio merely from numeric dtype.
    """
    variability = 'continuous'
    kind = 'quantitative (metric)'
    if name in ('unit', 'hs'):
        scale, kind, variability = 'Nominal', 'qualitative (categorical)', 'categorical'
        reason = 'Identifier/label only; arithmetic on codes is not meaningful.'
    elif name == 'Fc':
        scale, kind, variability = 'Ordinal', 'qualitative (categorical)', 'ordered categorical'
        reason = 'Short < medium < long; gaps between class codes are not equal quantities.'
    elif name == 'cycle':
        scale, variability = 'Interval', 'discrete'
        reason = 'Sequential index with a chosen origin; cycle differences count flights, ratios of index labels are not interpreted.'
    elif name == 'RUL':
        scale, variability = 'Ratio', 'discrete'
        reason = 'Count of remaining flight cycles; zero means no cycles remain under the verified label convention.'
    elif name == 'alt':
        scale = 'Interval'
        reason = 'Altitude uses a reference datum; sea-level zero does not mean absence of distance.'
    elif name == 'TRA':
        scale = 'Interval'
        reason = 'Working classification: control-position scale; source does not justify a physical twice-as-much interpretation.'
    elif name.startswith('Sm'):
        scale = 'Unconfirmed'
        reason = 'Confirm source definition/zero-point convention before interpreting ratios.'
    elif group == 'T':
        scale = 'Interval'
        reason = 'Working classification for baseline-relative simulator modifiers; zero is nominal setting, not absence of health.'
    else:
        scale = 'Ratio'
        reason = 'Absolute temperature, speed, flow, pressure, or physical ratio with meaningful zero; source units apply.'
    operators = {'Nominal': '==, !=', 'Ordinal': '==, !=, <, <=, >, >=',
                 'Interval': '==, !=, <, <=, >, >=, +, -',
                 'Ratio': '==, !=, <, <=, >, >=, +, -, *, /',
                 'Unconfirmed': 'Confirm semantics first'}[scale]
    return dict(attribute_type=kind, variability=variability, scale=scale,
                operators=operators, scale_reason=reason)


def lecturer_feature_table(dictionary, stats, sample):
    """Lecturer-style summary; exact counts/ranges vs sample uniques labelled."""
    result = stats.merge(dictionary, on=['group', 'feature'], validate='many_to_one')
    uniques = sample.groupby(['dataset', 'partition']).agg(
        {name: 'nunique' for name in dictionary.feature}).reset_index().melt(
            id_vars=['dataset', 'partition'], var_name='feature', value_name='Unique (sample)')
    result = result.merge(uniques, on=['dataset', 'partition', 'feature'], validate='one_to_one')
    result['Non-Null (full)'] = result.rows - result.missing
    result['Null Values'] = np.where(result.missing > 0, 'Yes', 'No')
    result['Value Range (full)'] = result.apply(lambda r: f'{r.minimum:.6g} – {r.maximum:.6g}', axis=1)
    result = result.rename(columns={'feature': 'Column Name', 'dtype': 'Dtype', 'scale': 'Scale',
                                    'operators': 'Operators', 'scale_reason': 'Notes'})
    return result[['dataset', 'partition', 'group', 'Column Name', 'Dtype',
                   'Non-Null (full)', 'Unique (sample)', 'attribute_type', 'variability',
                   'Scale', 'Operators', 'Value Range (full)', 'Null Values', 'Notes']]


def scan_file(path, chunk_rows=100_000, sample_rows=12_000):
    """Full scan + bounded, evenly spaced diagnostic sample per partition.

    Exact totals/min/max/non-finite counts cover every numeric array. Per-cycle
    means cover every reading of W and X_s. No entire raw partition is loaded.
    A repeated (unit, cycle) is expected: a cycle contains many readings.
    """
    dataset = path.stem.split('_')[1].split('-')[0]
    stats, cycles, samples, checks = [], [], [], []
    with h5py.File(path, 'r') as hdf:
        names = {g: column_names(hdf, g) for g in GROUPS}
        for part in PARTITIONS:
            n = len(hdf['A_' + part])
            arrays = {g: hdf[g + '_' + part] for g in GROUPS}
            assert all(a.shape == (n, len(names[g])) for g, a in arrays.items()), 'Misaligned arrays'
            assert all(np.issubdtype(a.dtype, np.number) for a in arrays.values()), 'Non-numeric data'
            accum = {g: dict(count=np.zeros(len(names[g]), dtype=np.int64),
                            missing=np.zeros(len(names[g]), dtype=np.int64),
                            infinite=np.zeros(len(names[g]), dtype=np.int64),
                            mean=np.zeros(len(names[g])), m2=np.zeros(len(names[g])),
                            minimum=np.full(len(names[g]), np.inf), maximum=np.full(len(names[g]), -np.inf)) for g in GROUPS}
            parts, previous, adjacent_duplicates, invalid_categories, invalid_indices, reversals = [], None, 0, 0, 0, 0
            previous_key = None
            for start in range(0, n, chunk_rows):
                blocks = {g: a[start:start + chunk_rows] for g, a in arrays.items()}
                # Parallel variance update (stable, unlike E[x²] - E[x]²).
                for g, block in blocks.items():
                    a = accum[g]
                    finite = np.isfinite(block)
                    count = finite.sum(axis=0)
                    safe = np.where(finite, block, 0.0)
                    mean = np.divide(safe.sum(axis=0), count, out=np.zeros(len(count)), where=count > 0)
                    m2 = np.where(finite, block - mean, 0.0)
                    m2 = (m2 * m2).sum(axis=0)
                    total = a['count'] + count
                    delta = mean - a['mean']
                    a['m2'] += m2 + np.divide(delta**2 * a['count'] * count, total, out=np.zeros(len(count)), where=total > 0)
                    a['mean'] += np.divide(delta * count, total, out=np.zeros(len(count)), where=total > 0)
                    a['count'] = total
                    a['missing'] += np.isnan(block).sum(axis=0)
                    a['infinite'] += np.isinf(block).sum(axis=0)
                    a['minimum'] = np.minimum(a['minimum'], np.where(finite, block, np.inf).min(axis=0))
                    a['maximum'] = np.maximum(a['maximum'], np.where(finite, block, -np.inf).max(axis=0))
                all_values = np.column_stack([blocks[g] for g in GROUPS])
                adjacent_duplicates += int(np.all(all_values[1:] == all_values[:-1], axis=1).sum())
                if previous is not None:
                    adjacent_duplicates += int(np.array_equal(previous, all_values[0]))
                previous = all_values[-1].copy()
                aux = blocks['A']
                invalid_categories += int((~np.isin(aux[:, 2], [1, 2, 3])).sum() + (~np.isin(aux[:, 3], [0, 1])).sum())
                invalid_indices += int(((aux[:, :2] < 1) | (aux[:, :2] != np.floor(aux[:, :2]))).sum())
                keys = aux[:, :2]
                if previous_key is not None:
                    keys = np.vstack([previous_key, keys])
                reversals += int(((keys[1:, 0] == keys[:-1, 0]) & (keys[1:, 1] < keys[:-1, 1])).sum())
                previous_key = aux[-1, :2].copy()
                frame = pd.DataFrame(np.column_stack([aux, blocks['Y'], blocks['W'], blocks['X_s']]),
                                     columns=names['A'] + ['RUL'] + names['W'] + names['X_s'])
                grouped = frame.groupby(['unit', 'cycle'], sort=False)
                # Keep only small per-cycle aggregates after each chunk.
                aggregations = {'RUL': ['min', 'max'], 'Fc': ['min', 'max'], 'hs': ['min', 'max']}
                aggregations.update({v: ['sum', 'count'] for v in names['W'] + names['X_s']})
                agg = grouped.agg(aggregations)
                agg.columns = ['_'.join(c) for c in agg.columns]
                agg['readings'] = grouped.size()
                parts.append(agg.reset_index())
            combined = pd.concat(parts, ignore_index=True)
            how = {c: ('min' if c.endswith('_min') else 'max' if c.endswith('_max') else 'sum') for c in combined if c not in ('unit', 'cycle')}
            cycle = combined.groupby(['unit', 'cycle'], as_index=False).agg(how)
            for v in names['W'] + names['X_s']:
                cycle[v + '_mean'] = cycle.pop(v + '_sum') / cycle.pop(v + '_count')
            cycle.insert(0, 'partition', part)
            cycle.insert(0, 'dataset', dataset)
            cycle[['unit', 'cycle']] = cycle[['unit', 'cycle']].astype(int)
            cycles.append(cycle)
            # A diagnostic sample, NOT random training/test splitting.
            indices = np.unique(np.linspace(0, n - 1, min(sample_rows, n), dtype=np.int64))
            sample = pd.DataFrame(np.column_stack([arrays[g][indices] for g in GROUPS]),
                                  columns=sum([names[g] for g in GROUPS], []))
            duplicate_sample = int(sample.duplicated().sum())
            sample.insert(0, 'row_in_partition', indices)
            sample.insert(0, 'partition', part)
            sample.insert(0, 'dataset', dataset)
            samples.append(sample)
            for g, a in accum.items():
                for i, variable in enumerate(names[g]):
                    stats.append(dict(dataset=dataset, partition=part, group=g, feature=variable,
                                      rows=n, finite=int(a['count'][i]), missing=int(a['missing'][i]),
                                      infinite=int(a['infinite'][i]), minimum=a['minimum'][i], maximum=a['maximum'][i],
                                      mean=a['mean'][i], std=np.sqrt(a['m2'][i] / max(a['count'][i] - 1, 1))))
            checks.append(dict(dataset=dataset, partition=part, rows=n, aligned=True,
                               invalid_categories=invalid_categories, invalid_indices=invalid_indices,
                               within_unit_cycle_reversals=reversals, adjacent_exact_duplicates=adjacent_duplicates,
                               diagnostic_sample_rows=len(sample), sample_exact_duplicates=duplicate_sample))
            print(f'{dataset} / {part}: scanned {n:,} rows across all 47 fields', flush=True)
    return dict(stats=pd.DataFrame(stats), cycles=pd.concat(cycles, ignore_index=True),
                sample=pd.concat(samples, ignore_index=True), checks=pd.DataFrame(checks))


def engine_summary(cycles):
    engines = cycles.groupby(['dataset', 'partition', 'unit'], as_index=False).agg(
        readings=('readings', 'sum'), cycles=('cycle', 'nunique'), first_cycle=('cycle', 'min'),
        last_cycle=('cycle', 'max'), rul_min=('RUL_min', 'min'), rul_max=('RUL_max', 'max'),
        flight_class=('Fc_min', 'min'), flight_class_max=('Fc_max', 'max'),
        healthy_cycles=('hs_max', 'sum'), mean_altitude=('alt_mean', 'mean'))
    return engines


def consistency_report(cycles):
    """Per-engine label and cycle logic; failure cycle is observed retrospectively."""
    records = []
    for (ds, part, unit), rows in cycles.groupby(['dataset', 'partition', 'unit']):
        rows = rows.sort_values('cycle')
        expected = rows.cycle.max() - rows.cycle
        records.append(dict(dataset=ds, partition=part, unit=int(unit),
            inconsistent_rul_cycles=int((rows.RUL_min != rows.RUL_max).sum()),
            rul_formula_violations=int(((rows.RUL_min != expected) | (rows.RUL_max != expected)).sum()),
            noncontiguous_cycles=int((rows.cycle.diff().dropna() != 1).sum()),
            health_switch_back=int((rows.hs_min.diff().dropna() > 0).sum()),
            mixed_health_cycles=int((rows.hs_min != rows.hs_max).sum()),
            mixed_flight_class_cycles=int((rows.Fc_min != rows.Fc_max).sum())))
    return pd.DataFrame(records)


def outlier_screen(sample):
    """Tukey fences on DEVELOPMENT samples only; flags are not proof of errors."""
    records = []
    columns = [k for k in DEFINITIONS if k not in ('unit', 'cycle', 'Fc', 'hs', 'RUL')]
    for ds, rows in sample[sample.partition == 'dev'].groupby('dataset'):
        for col in columns:
            q1, q3 = rows[col].quantile([.25, .75])
            iqr = q3 - q1
            flagged = (rows[col] < q1 - 1.5 * iqr) | (rows[col] > q3 + 1.5 * iqr)
            records.append(dict(dataset=ds, feature=col, sample_rows=len(rows), q1=q1, q3=q3,
                                iqr=iqr, flagged=int(flagged.sum()), flagged_pct=100 * flagged.mean()))
    return pd.DataFrame(records)


def first_flight(path, partition='dev'):
    """Read only the first contiguous flight; preserves its original ordering."""
    with h5py.File(path, 'r') as hdf:
        first = hdf['A_' + partition][0, :2]
        # Flights are far smaller than this bound in the verified files.
        aux = hdf['A_' + partition][:100_000]
        match = (aux[:, :2] == first).all(axis=1)
        stop = np.flatnonzero(~match)
        end = int(stop[0]) if len(stop) else len(aux)
        assert end < 100_000, 'Increase first-flight bound explicitly'
        frame = pd.DataFrame(hdf['W_' + partition][:end], columns=column_names(hdf, 'W'))
        for i, name in enumerate(column_names(hdf, 'X_s')):
            frame[name] = hdf['X_s_' + partition][:end, i]
        return frame, int(first[0]), int(first[1])


def source_manifest(paths):
    """SHA-256 gives byte identity, not proof of upstream provenance or licensing."""
    records = []
    for path in paths:
        digest = hashlib.sha256()
        with path.open('rb') as stream:
            for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
                digest.update(block)
        records.append(dict(file=path.name, bytes=path.stat().st_size, sha256=digest.hexdigest()))
    return records


def environment_versions():
    return dict(python=platform.python_version(), **{name: importlib.metadata.version(name) for name in
        ['numpy', 'pandas', 'h5py', 'matplotlib', 'scikit-learn', 'joblib']})


# Task 4 helpers — flight aggregation and train-only preprocessing


# raw name -> output stem, physical unit, exact/declared conversion factor.
CHANNELS = {
    'alt': ('alt_m', 'm', 0.3048), 'Mach': ('Mach', 'dimensionless', 1.),
    'TRA': ('TRA_pct', '%', 1.), 'T2': ('T2_K', 'K', 5/9),
    'T24': ('T24_K', 'K', 5/9), 'T30': ('T30_K', 'K', 5/9),
    'T48': ('T48_K', 'K', 5/9), 'T50': ('T50_K', 'K', 5/9),
    'P15': ('P15_kPa', 'kPa', 6.894757293168),
    'P21': ('P21_kPa', 'kPa', 6.894757293168),
    'P24': ('P24_kPa', 'kPa', 6.894757293168),
    'Ps30': ('Ps30_kPa', 'kPa', 6.894757293168),
    'P40': ('P40_kPa', 'kPa', 6.894757293168),
    'P50': ('P50_kPa', 'kPa', 6.894757293168),
    'Nf': ('Nf_rpm', 'rpm', 1.), 'Nc': ('Nc_rpm', 'rpm', 1.),
    'Wf': ('Wf_kg_s', 'kg/s', 0.45359237),
}
HISTORY_CHANNELS = ['T48_K', 'Nc_rpm', 'Wf_kg_s']
NUMERIC_BASE = [v[0] + '_mean' for v in CHANNELS.values()] + ['n_readings']
META = ['dataset', 'source_partition', 'unit', 'cycle', 'engine_id', 'conservative_group', 'flight_class', 'split']


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8*1024*1024), b''):
            digest.update(block)
    return digest.hexdigest()


def feature_catalog(window=3):
    records = []
    for raw, (stem, unit, factor) in CHANNELS.items():
        for suffix, formula in [('mean', 'Mean of finite readings in the current completed flight'),
                                ('std', 'Sample standard deviation of finite readings in the current flight (ddof=1)')]:
            records.append(dict(feature=f'{stem}_{suffix}', family='current_flight', source=raw,
                unit=unit, definition=formula, conversion_factor=factor, available='end of current flight',
                baseline=(suffix=='mean')))
    records.append(dict(feature='n_readings', family='current_flight', source='row count', unit='readings',
        definition='Number of ordered readings in current flight; proxy for observed flight length, not verified seconds',
        conversion_factor=1, available='end of current flight', baseline=True))
    for stem in HISTORY_CHANNELS:
        for suffix, definition in [(f'trailing{window}', f'Mean of current and up to {window-1} previous flight means, within the same history'),
                                   ('delta_prev', 'Current flight mean minus previous flight mean; missing on first observed flight')]:
            records.append(dict(feature=f'{stem}_{suffix}', family='causal_history', source=stem,
                unit=CHANNELS[next(raw for raw,v in CHANNELS.items() if v[0]==stem)][1], definition=definition,
                conversion_factor=1, available='end of current flight; no future flights', baseline=False))
    for name, definition, unit in [
        ('lpc_pressure_ratio', 'P24 mean / P21 mean, both total pressures', 'dimensionless'),
        ('burner_to_lpt_pressure_ratio', 'P40 mean / P50 mean; diagnostic ratio, not calibrated efficiency', 'dimensionless'),
        ('hpt_to_lpt_temperature_drop_K', 'T48 mean minus T50 mean; diagnostic temperature difference', 'K difference'),
        ('core_to_fan_speed_ratio', 'Nc mean / Nf mean; diagnostic shaft speed ratio', 'dimensionless')]:
        records.append(dict(feature=name, family='physical_combination', source='current flight means',
            unit=unit, definition=definition, conversion_factor=1, available='end of current flight', baseline=False))
    return pd.DataFrame(records)


def aggregate_file(path, chunk_rows=100_000):
    """Scan relevant raw columns; merge stable within-chunk flight moments.

    Invalid predictor numbers become NaN, not invented measurements. Broken
    keys/targets/categorical codes stop the run; they must not be guessed.
    Repeated unit/cycle keys are legitimate within-flight readings, not duplicates.
    """
    dataset = Path(path).stem.split('_')[1].split('-')[0]
    output, audit = [], []
    with h5py.File(path, 'r') as hdf:
        for part in ['dev', 'test']:
            n = len(hdf['A_'+part])
            if any(len(hdf[g+'_'+part]) != n for g in ['W','X_s','Y']):
                raise ValueError('Array rows are not aligned')
            source_names = column_names(hdf,'W') + column_names(hdf,'X_s')
            if not set(CHANNELS).issubset(source_names):
                raise ValueError('Missing required predictor channels')
            positions = [source_names.index(k) for k in CHANNELS]
            stems = [v[0] for v in CHANNELS.values()]
            factors = np.array([v[2] for v in CHANNELS.values()])
            counts = dict(dataset=dataset, partition=part, raw_readings=n,
                          predictor_nonfinite=0, impossible_predictor_values=0,
                          readings_removed=0, invalid_key_or_label_rows=0)
            pieces = []
            previous = None
            for start in range(0, n, chunk_rows):
                aux = hdf['A_'+part][start:start+chunk_rows]
                y = hdf['Y_'+part][start:start+chunk_rows, 0]
                # Keys and categories must be interpretable; never median-impute IDs/labels.
                invalid = (~np.isfinite(aux[:, :3]).all(axis=1) |
                           (aux[:, :2] < 1).any(axis=1) |
                           (aux[:, :2] != np.floor(aux[:, :2])).any(axis=1) |
                           ~np.isin(aux[:, 2], [1,2,3]) |
                           ~np.isfinite(y) | (y < 0) | (y != np.floor(y)))
                if invalid.any():
                    raise ValueError(f'{dataset}/{part}: invalid key/category/RUL; no output written')
                keys = np.column_stack([aux[:,0], aux[:,1]])
                order = np.vstack([previous,keys]) if previous is not None else keys
                if ((order[1:,0] == order[:-1,0]) & (order[1:,1] < order[:-1,1])).any():
                    raise ValueError('Cycle order reverses within an engine')
                previous=keys[-1].copy()
                raw = np.column_stack([hdf['W_'+part][start:start+chunk_rows],
                                       hdf['X_s_'+part][start:start+chunk_rows]])[:,positions]
                finite=np.isfinite(raw)
                counts['predictor_nonfinite'] += int((~finite).sum())
                bad = np.zeros_like(finite)
                for j,name in enumerate(CHANNELS):
                    if name.startswith(('T2','T3','T4','T5','P','N')) and name != 'TRA':
                        bad[:,j] = finite[:,j] & (raw[:,j] <= 0)
                    elif name in ['Mach','Wf']:
                        bad[:,j] = finite[:,j] & (raw[:,j] < 0)
                counts['impossible_predictor_values'] += int(bad.sum())
                raw[~finite | bad]=np.nan
                values=raw*factors
                frame=pd.DataFrame(values,columns=stems)
                frame['unit']=aux[:,0].astype(int);frame['cycle']=aux[:,1].astype(int)
                frame['flight_class']=aux[:,2].astype(int);frame['RUL']=y
                grouped=frame.groupby(['unit','cycle'],sort=True)
                agg=grouped[stems].agg(['count','mean','var'])
                agg.columns=['__'.join(c) for c in agg.columns]
                agg['n_readings']=grouped.size()
                for col in ['RUL','flight_class']:
                    agg[col+'_min']=grouped[col].min();agg[col+'_max']=grouped[col].max()
                pieces.append(agg.reset_index())
            combined=pd.concat(pieces,ignore_index=True)
            records=[]
            for (unit,cycle), chunks in combined.groupby(['unit','cycle'],sort=True):
                row=dict(dataset=dataset,source_partition=part,unit=int(unit),cycle=int(cycle),
                         n_readings=int(chunks.n_readings.sum()))
                for label in ['RUL','flight_class']:
                    if chunks[label+'_min'].min() != chunks[label+'_max'].max():
                        raise ValueError(f'Inconsistent {label} within a flight')
                    row[label]=int(chunks[label+'_min'].min())
                for stem in stems:
                    count=chunks[stem+'__count'].to_numpy()
                    means=chunks[stem+'__mean'].to_numpy()
                    valid=count>0
                    total=int(count.sum())
                    mean=np.sum(count[valid]*means[valid])/total if total else np.nan
                    m2=np.sum(chunks[stem+'__var'].fillna(0).to_numpy()*np.maximum(count-1,0))
                    m2+=np.sum(count[valid]*(means[valid]-mean)**2)
                    row[stem+'_mean']=mean
                    row[stem+'_std']=np.sqrt(max(m2/(total-1),0)) if total>1 else np.nan
                records.append(row)
            flights=pd.DataFrame(records)
            if flights.duplicated(['unit','cycle']).any():
                raise ValueError('Unexpected duplicate aggregate flight key')
            # Label-only retrospective audit; engine lifetime is never a feature.
            final=flights.groupby('unit').cycle.transform('max')
            if not (flights.RUL == final-flights.cycle).all():
                raise ValueError('RUL audit fails: inspect labels, do not repair using future lifetime')
            for _, history in flights.groupby('unit'):
                if not (history.cycle.diff().dropna()==1).all() or history.flight_class.nunique()!=1:
                    raise ValueError('Noncontiguous cycles or changing flight class')
            output.append(flights);audit.append(counts)
            print(f'{dataset}/{part}: {n:,} readings → {len(flights):,} completed flights',flush=True)
    return pd.concat(output,ignore_index=True),pd.DataFrame(audit)


def engineer_features(flights, window=3):
    """Each row depends only on that history's current or earlier flights."""
    rows=flights.sort_values(['dataset','source_partition','unit','cycle']).reset_index(drop=True).copy()
    rows['engine_id']=rows.dataset+':'+rows.unit.astype(str)
    # Equal IDs are linked conservatively; this does not establish shared identity.
    rows['conservative_group']='unit:'+rows.unit.astype(str)
    groups=rows.groupby(['dataset','source_partition','unit'],sort=False)
    for stem in HISTORY_CHANNELS:
        source=stem+'_mean'
        rows[stem+f'_trailing{window}']=groups[source].transform(lambda v:v.rolling(window,min_periods=1).mean())
        rows[stem+'_delta_prev']=groups[source].diff()
    def divide(a,b):
        return rows[a].div(rows[b].where(rows[b] != 0))
    rows['lpc_pressure_ratio']=divide('P24_kPa_mean','P21_kPa_mean')
    rows['burner_to_lpt_pressure_ratio']=divide('P40_kPa_mean','P50_kPa_mean')
    rows['hpt_to_lpt_temperature_drop_K']=rows.T48_K_mean-rows.T50_K_mean
    rows['core_to_fan_speed_ratio']=divide('Nc_rpm_mean','Nf_rpm_mean')
    return rows


def assign_splits(features, validation_unit_ids):
    rows=features.copy()
    reserved=set(rows.loc[rows.source_partition=='test','unit'])
    val=set(validation_unit_ids)
    if reserved & val:
        raise ValueError('Validation IDs overlap provided test IDs')
    rows['split']=np.select([
        rows.source_partition=='test',
        rows.unit.isin(reserved), rows.unit.isin(val)],
        ['test','quarantine_test_related','validation'],default='train')
    active=rows[rows.split!='quarantine_test_related']
    if active.groupby('conservative_group').split.nunique().max()!=1:
        raise ValueError('A conservative engine group crosses active splits')
    for ds,group in rows.groupby('dataset'):
        if set(group.loc[group.source_partition=='dev','unit']) & set(group.loc[group.source_partition=='test','unit']):
            raise ValueError(f'{ds}: supplied partitions overlap')
    return rows


def make_preprocessor(numeric_features):
    """Impute/scale numeric values; one-hot encode collection identity, not IDs."""
    return ColumnTransformer([
        ('numeric',Pipeline([
            ('imputer',SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True)),
            ('scaler',StandardScaler()),
        ]),list(numeric_features)),
        ('source',OneHotEncoder(categories=[['DS01','DS02']],handle_unknown='error',sparse_output=False),['dataset'])
    ],remainder='drop',verbose_feature_names_out=True)


def verify_version(directory):
    manifest=json.loads((directory/'manifest.json').read_text())
    for artifact in manifest['artifacts']:
        path=directory/artifact['file']
        if not path.is_file() or sha256(path)!=artifact['sha256']:
            raise ValueError(f'Versioned artifact changed or missing: {path}')
    return manifest


def prepare_data(root, raw_dir):
    root=Path(root).resolve()
    config = PREPROCESSING_CONFIG
    fixed_contract = {
        'schema_version': 'task4-v1', 'prediction_point': 'end_of_completed_flight',
        'cross_dataset_grouping': 'conservatively_link_equal_unit_ids',
        'excluded_sensor': 'P2',
        'numeric_imputation': 'training_median_with_missing_indicators',
        'scaling': 'training_standard_score_ddof_0', 'categorical_predictors': ['dataset'],
        'outlier_policy': 'retain_finite_values_no_IQR_deletion',
    }
    for name, expected in fixed_contract.items():
        if config.get(name) != expected:
            raise ValueError(f'Unsupported {name}: changing this policy requires a new implementation/schema')
    if config['chunk_rows'] < 1 or config['rolling_window_flights'] < 1:
        raise ValueError('Chunk size and trailing window must be positive')
    paths = [raw_dir / name for name in config['files']]
    for path in paths:
        if not path.is_file(): raise FileNotFoundError(f'Expected raw file: {path}')
    raw_manifest=[dict(file=p.name,bytes=p.stat().st_size,sha256=sha256(p)) for p in paths]
    versions={name:importlib.metadata.version(name) for name in ['numpy','pandas','h5py','scikit-learn','scipy','joblib']}
    versions['python']=platform.python_version()
    script = Path(__file__).resolve()
    code_manifest = {script.name: sha256(script)}
    fingerprint=hashlib.sha256(json.dumps(dict(config=config,raw=raw_manifest,versions=versions,code=code_manifest),sort_keys=True).encode()).hexdigest()
    version_id=config['schema_version']+'-'+fingerprint[:12]
    parent=root/'data/processed';parent.mkdir(parents=True,exist_ok=True)
    destination=parent/version_id
    if destination.exists():
        manifest=verify_version(destination)
        export_evidence(root,destination,manifest)
        print('Verified existing immutable version:',version_id,flush=True)
        return destination,manifest
    results=[aggregate_file(p,config['chunk_rows']) for p in paths]
    flights=pd.concat([r[0] for r in results],ignore_index=True)
    audit=pd.concat([r[1] for r in results],ignore_index=True)
    if flights.duplicated(['dataset','unit','cycle']).any(): raise ValueError('Integrated flight key collision')
    features=assign_splits(engineer_features(flights,config['rolling_window_flights']),config['validation_unit_ids'])
    catalog=feature_catalog(config['rolling_window_flights'])
    numeric=catalog.feature.tolist()
    if len(numeric)!=len(set(numeric)):raise ValueError('Duplicate feature names')
    features[numeric]=features[numeric].replace([np.inf,-np.inf],np.nan)
    training=features[features.split=='train']
    if training.empty or set(training.dataset)!=set(['DS01','DS02']):raise ValueError('Training does not cover both datasets')
    if training[numeric].isna().all().any():raise ValueError('An entire training feature is missing; review instead of inventing values')
    preprocessing=make_preprocessor(numeric)
    preprocessing.fit(training[numeric+['dataset']])
    output_names=preprocessing.get_feature_names_out().tolist()
    split_summary=features.groupby(['dataset','source_partition','split'],as_index=False).agg(
        flights=('cycle','size'),histories=('engine_id','nunique'),raw_readings=('n_readings','sum'))
    assignment=features[
        ['dataset','source_partition','unit','engine_id','conservative_group','flight_class','split']].drop_duplicates()
    imputer=preprocessing.named_transformers_['numeric'].named_steps['imputer']
    scaler=preprocessing.named_transformers_['numeric'].named_steps['scaler']
    scaling=pd.DataFrame({'output_feature':output_names[:len(scaler.mean_)],
                          'training_mean':scaler.mean_,'training_scale':scaler.scale_})
    imputation=pd.DataFrame({'feature':numeric,'training_median':imputer.statistics_,
        'missing_train':training[numeric].isna().sum().to_numpy(),
        'missing_all':features[numeric].isna().sum().to_numpy()})
    temp=Path(tempfile.mkdtemp(prefix='.building-',dir=parent))
    try:
        features.to_csv(temp/'flights_features.csv',index=False,float_format='%.12g')
        features[features.split=='quarantine_test_related'].to_csv(temp/'quarantine.csv',index=False,float_format='%.12g')
        shapes={}
        for split in ['train','validation','test']:
            selected=features[features.split==split]
            X=preprocessing.transform(selected[numeric+['dataset']])
            if not np.isfinite(X).all():raise ValueError('Non-finite transformed matrix')
            pd.DataFrame(X,columns=output_names).to_csv(temp/f'X_{split}.csv',index=False,float_format='%.12g')
            selected[['RUL']].to_csv(temp/f'y_{split}.csv',index=False)
            selected[META].to_csv(temp/f'rows_{split}.csv',index=False)
            shapes[split]=list(X.shape)
        joblib.dump(preprocessing,temp/'preprocessor.joblib')
        catalog.to_csv(temp/'feature_catalog.csv',index=False)
        split_summary.to_csv(temp/'split_summary.csv',index=False)
        assignment.to_csv(temp/'engine_splits.csv',index=False)
        audit.to_csv(temp/'cleaning_audit.csv',index=False)
        scaling.to_csv(temp/'scaling_parameters.csv',index=False)
        imputation.to_csv(temp/'imputation_parameters.csv',index=False)
        baseline_columns=['numeric__'+name for name in NUMERIC_BASE]+['source__dataset_DS01','source__dataset_DS02']
        (temp/'baseline_columns.json').write_text(json.dumps(baseline_columns,indent=2)+'\n')
        manifest=dict(version_id=version_id,fingerprint=fingerprint,
            created_at=datetime.now(ZoneInfo('Europe/Berlin')).isoformat(),
            config=config,raw_files=raw_manifest,environment=versions,code=code_manifest,
            raw_readings=int(features.n_readings.sum()),processed_flights=len(features),engine_histories=int(features.engine_id.nunique()),
            numeric_features=len(numeric),model_columns=len(output_names),baseline_columns=len(baseline_columns),
            missing_numeric_features=int(features[numeric].isna().sum().sum()),
            missing_by_split={p:int(g[numeric].isna().sum().sum()) for p,g in features.groupby('split')},
            learned_missing_indicators=[numeric[i] for i in imputer.indicator_.features_],
            matrix_shapes=shapes,quarantined_flights=int((features.split=='quarantine_test_related').sum()),
            predictor_nonfinite=int(audit.predictor_nonfinite.sum()),
            impossible_predictor_values=int(audit.impossible_predictor_values.sum()),readings_removed=int(audit.readings_removed.sum()),
            fitting_rows=len(training),fitting_engine_groups=sorted(training.conservative_group.unique()),
            artifacts=[])
        manifest['fit_numeric_max_abs_mean']=float(np.abs(scaler.transform(imputer.transform(training[numeric])).mean(axis=0)).max())
        for path in sorted(temp.iterdir()):
            manifest['artifacts'].append(dict(file=path.name,bytes=path.stat().st_size,sha256=sha256(path)))
        (temp/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        temp.rename(destination)
    except BaseException:
        shutil.rmtree(temp,ignore_errors=True)
        raise
    export_evidence(root,destination,manifest)
    print('Created immutable prepared version:',version_id,flush=True)
    return destination,manifest


def export_evidence(root,directory,manifest):
    """Only compact review evidence goes under reports, never full model tables."""
    evidence=Path(root)/'reports/results/task4';evidence.mkdir(parents=True,exist_ok=True)
    for name in ['manifest.json','feature_catalog.csv','split_summary.csv','engine_splits.csv',
                 'cleaning_audit.csv','scaling_parameters.csv','imputation_parameters.csv','baseline_columns.json']:
        shutil.copyfile(directory/name,evidence/name)
    preview=pd.read_csv(directory/'flights_features.csv',nrows=5)[
        ['dataset','unit','cycle','split','n_readings','alt_m_mean','T48_K_mean','T48_K_delta_prev','RUL']]
    preview.to_csv(evidence/'prepared_preview.csv',index=False)


# Task 5 helpers — input reconstruction and descriptive summaries


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reconstruct_flights(root):
    """Reconstruct available means/history from audited Task 3 aggregates.

    Within-flight standard deviations cannot be recovered from means. This table
    intentionally is NOT a replacement for the full Task 4 model representation.
    """
    root=Path(root)
    cycles=pd.read_csv(root/'reports/results/cycles.csv')
    expected=pd.read_csv(root/'reports/results/task4/engine_splits.csv')
    config = PREPROCESSING_CONFIG
    keys=['dataset','partition','unit','cycle']
    if cycles.duplicated(keys).any():raise ValueError('Duplicate flight keys')
    if (cycles.RUL_min!=cycles.RUL_max).any() or (cycles.Fc_min!=cycles.Fc_max).any():
        raise ValueError('Inconsistent flight metadata or target')
    flights=cycles[['dataset','partition','unit','cycle','readings','Fc_min','RUL_min']].rename(
        columns={'partition':'source_partition','readings':'n_readings','Fc_min':'flight_class','RUL_min':'RUL'}).copy()
    flights[['unit','cycle','n_readings','flight_class','RUL']]=flights[['unit','cycle','n_readings','flight_class','RUL']].astype(int)
    for source,(stem,_,factor) in CHANNELS.items():flights[stem+'_mean']=cycles[source+'_mean']*factor
    flights=assign_splits(engineer_features(flights,config['rolling_window_flights']),config['validation_unit_ids'])
    check=flights.merge(expected[['dataset','source_partition','unit','split']],on=['dataset','source_partition','unit'],
                        suffixes=('','_expected'),how='left',validate='many_to_one')
    if not (check.split==check.split_expected).all():raise ValueError('Reconstructed split differs from Task 4 assignments')
    out=root/'reports/results/task5';out.mkdir(parents=True,exist_ok=True)
    path=out/'flights_features_from_cycles.csv'
    flights.to_csv(path,index=False,float_format='%.12g')
    return flights


def load_flights(root,source='reconstructed'):
    root=Path(root)
    manifest=json.loads((root/'reports/results/task4/manifest.json').read_text())
    if source=='reconstructed':
        flights=reconstruct_flights(root)
        source_path=root/'reports/results/task5/flights_features_from_cycles.csv'
        label='Task 3 cycle aggregates; reconstructed means and causal history, not full Task 4 variances'
    elif source=='full_task4':
        folder=root/'data/processed'/manifest['version_id']
        verify_version(folder)
        source_path=folder/'flights_features.csv';flights=pd.read_csv(source_path)
        label='Hash-verified full local Task 4 prepared features'
    else:raise ValueError('Choose reconstructed or full_task4 explicitly')
    if len(flights)!=manifest['processed_flights']:raise ValueError('Unexpected flight count')
    active=flights[flights.split!='quarantine_test_related']
    if (active.groupby('conservative_group').split.nunique()>1).any():raise ValueError('Engine groups cross active splits')
    provenance=dict(source=source,description=label,source_path=str(source_path.relative_to(root)),
        sha256=digest(source_path),task4_version=manifest['version_id'],
        cycle_export_sha256=digest(root/'reports/results/cycles.csv'),
        split_export_sha256=digest(root/'reports/results/task4/engine_splits.csv'),
        row_count=len(flights),training_flights=int((flights.split=='train').sum()),
        analysis_scope='Training hypotheses; fixed descriptive validation check; no test/quarantine hypothesis development',
        independence='Seven training source histories, six conservative unit-ID groups; cross-subset independence unresolved')
    return flights,provenance


def training_insights(train):
    """Compute only from explicitly labelled training rows."""
    if train.empty or not train.split.eq('train').all():raise ValueError('Insights require training rows only')
    sensors=['T48_K_mean','Nc_rpm_mean','Wf_kg_s_mean']
    correlations=[]
    for eid,group in train.groupby('engine_id'):
        for sensor in sensors:
            correlations.append(dict(engine_id=eid,sensor=sensor,r=float(group[['RUL',sensor]].corr().iloc[0,1])))
    corr=pd.DataFrame(correlations)
    stages=pd.cut(train.RUL,[-1,20,50,np.inf],labels=['Late','Middle','Early'])
    per_engine=train.assign(life_stage=stages).groupby(['engine_id','life_stage'],observed=True)[sensors].median()
    paired=per_engine['T48_K_mean'].unstack('life_stage')
    difference=paired['Late']-paired['Early']
    conditions=train.assign(life_stage=stages).groupby('life_stage',observed=True)[['alt_m_mean','Mach_mean','TRA_pct_mean']].median()
    t48=corr[corr.sensor=='T48_K_mean']
    deltas=['T48_K_delta_prev','Nc_rpm_delta_prev','Wf_kg_s_delta_prev']
    return dict(training_flights=len(train),source_histories=int(train.engine_id.nunique()),
        conservative_groups=int(train.conservative_group.nunique()),
        rul_mean=float(train.RUL.mean()),rul_min=int(train.RUL.min()),rul_max=int(train.RUL.max()),
        t48_r_min=float(t48.r.min()),t48_r_max=float(t48.r.max()),t48_negative_histories=int((t48.r<0).sum()),
        late_minus_early_T48_K_median=float(difference.median()),
        late_minus_early_T48_K_min=float(difference.min()),late_minus_early_T48_K_max=float(difference.max()),
        paired_T48_histories=int(difference.notna().sum()),
        delta_nonmissing_counts={name:int(train[name].notna().sum()) for name in deltas},
        delta_rul_correlations={name:float(train[['RUL',name]].corr().iloc[0,1]) for name in deltas},
        condition_stage_medians=json.loads(conditions.reset_index().to_json(orient='records')),
        sensor_correlation_ranges={name:dict(min=float(g.r.min()),max=float(g.r.max())) for name,g in corr.groupby('sensor')},
        limitations=['Correlations are descriptive, not causal or hypothesis-test p-values',
                     'Flights within histories are dependent; shared IDs are conservatively linked',
                     'Operating-stage summaries are flight weighted',
                     'RUL stages are retrospective target groups, never prediction inputs',
                     'Validation has already been inspected during branch review; this is not a blinded confirmation'])


def insight_markdown(info):
    ranges=info['sensor_correlation_ranges']
    return f'''### Training findings recorded before the validation output
- **H1 — sensor association:** T48–RUL Pearson r is negative in {info['t48_negative_histories']}/{info['source_histories']} training histories, ranging from {info['t48_r_min']:.3f} to {info['t48_r_max']:.3f}. This is exploratory association, not proof of wear causality or validated prediction.
- **Retrospective grouping:** paired late-minus-early T48 engine medians are higher by a median {info['late_minus_early_T48_K_median']:.2f} K across {info['paired_T48_histories']} histories (range {info['late_minus_early_T48_K_min']:.2f}–{info['late_minus_early_T48_K_max']:.2f} K). Groups use true RUL (0–20, 21–50, >50), so they cannot be deployed as known inputs.
- **H2 — historical changes:** each difference has {next(iter(info['delta_nonmissing_counts'].values()))} observed training values; the first flight in each history has no previous observation. Differences describe short-term changes; added predictive value is untested.
- **H3 — operating context:** altitude/Mach/throttle vary across flights and groups. Displayed medians document context; they do not establish a causal or adjusted effect. Whole-flight summaries mix phases.
- **H4 — heterogeneity:** Nc–RUL r ranges from {ranges['Nc_rpm_mean']['min']:.3f} to {ranges['Nc_rpm_mean']['max']:.3f}, including both signs. T48 association also varies in magnitude. A universal sensor threshold is not justified.

**Business interpretation:** temperature context and recent history are candidates for later RUL modeling. Overestimating RUL could delay an intervention; underestimating could prompt premature maintenance. We have not demonstrated forecast accuracy, costs, savings, or operational suitability.

**Evidence scope:** {info['training_flights']} flights; {info['source_histories']} dataset-scoped histories but only {info['conservative_groups']} conservative unit-ID groups. No independent-observation significance tests. These data had already been examined during the integration review; this write-up is not a preregistered or blinded hypothesis test.'''


# Analysis and reporting


def run_task3(root, raw_dir):
    """Audit the two HDF5 files and export quality evidence."""
    PATHS = [raw_dir / name for name in PREPROCESSING_CONFIG['files']]
    RESULTS, FIGURES = root / 'reports/results', root / 'reports/figures'
    RESULTS.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    CHUNK_ROWS, SAMPLE_ROWS = 100_000, 12_000  # diagnostic sample per partition
    ANALYSIS_DATE = datetime.now(ZoneInfo('Europe/Berlin')).date().isoformat()
    pd.set_option('display.max_rows', 60)
    pd.set_option('display.max_columns', 12)
    plt.rcParams.update({'figure.dpi': 110, 'figure.figsize': (11, 5),
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.titleweight': 'bold', 'font.size': 10,
                         'axes.prop_cycle': plt.cycler(color=['#c3441f','#386757','#b38b48','#617f98','#796d8f','#7c8d43'])})

    def save_figure(fig, name):
        fig.tight_layout()
        fig.savefig(FIGURES / f'{name}.svg', bbox_inches='tight', metadata={'Date': None})
        plt.close(fig)

    versions = environment_versions()
    print(pd.Series(versions, name='installed version').to_frame())

    inventory = file_inventory(PATHS)
    print(inventory[['dataset','array','shape','dtype','array_bytes']])
    file_sizes = inventory[['dataset','file','file_bytes']].drop_duplicates().copy()
    file_sizes['GiB'] = file_sizes.file_bytes / 1024**3
    print(file_sizes)
    # Peek at a few rows only: this does not load a full dataset.
    with h5py.File(PATHS[0], 'r') as hdf:
        print('Top-level names:', list(hdf.keys()))
        print('Raw feature metadata:', hdf['W_var'][:])

    dictionary = feature_dictionary(PATHS[0])
    # Ensure DS02 has the same columns; separate data do not imply identical trajectories.
    with h5py.File(PATHS[0], 'r') as first, h5py.File(PATHS[1], 'r') as second:
        assert all(column_names(first, g) == column_names(second, g) for g in GROUPS)
    print(dictionary)
    print('Stored fields:', len(dictionary))
    print('Candidate W + X_s predictors:', int(dictionary.group.isin(['W','X_s']).sum()))
    dictionary.to_csv(RESULTS / 'feature_dictionary.csv', index=False)

    with h5py.File(PATHS[0], 'r') as hdf:
        preview = pd.DataFrame(np.column_stack([hdf['A_dev'][:5], hdf['W_dev'][:5],
                                                hdf['X_s_dev'][:5], hdf['Y_dev'][:5]]),
                               columns=column_names(hdf,'A') + column_names(hdf,'W') +
                                       column_names(hdf,'X_s') + ['RUL'])
    print(preview)

    audits = [scan_file(path, chunk_rows=CHUNK_ROWS, sample_rows=SAMPLE_ROWS) for path in PATHS]
    stats = pd.concat([a['stats'] for a in audits], ignore_index=True)
    cycles = pd.concat([a['cycles'] for a in audits], ignore_index=True)
    sample = pd.concat([a['sample'] for a in audits], ignore_index=True)
    checks = pd.concat([a['checks'] for a in audits], ignore_index=True)
    engines = engine_summary(cycles)
    consistency = consistency_report(cycles)

    # A unit identifier is scoped by dataset: do not merge shared unit IDs across subsets or assume their independence.
    overlap = {ds: sorted(set(rows.loc[rows.partition=='dev','unit']) &
                           set(rows.loc[rows.partition=='test','unit']))
               for ds, rows in engines.groupby('dataset')}
    print('Development/test engine overlap within each dataset:', overlap)
    assert all(not values for values in overlap.values())
    print(checks)
    print(engines)

    feature_table = lecturer_feature_table(dictionary, stats, sample)
    print(feature_table[(feature_table.dataset=='DS01') & (feature_table.partition=='dev')])
    feature_table.to_csv(RESULTS / 'feature_description_table.csv', index=False)

    # Teacher-style pandas inspection on a bounded diagnostic copy.
    small = sample[(sample.dataset=='DS01') & (sample.partition=='dev')].copy()
    print('Diagnostic sample shape:', small.shape)
    print(small.head(3))
    print(small.tail(3))
    small.info()

    # Demonstrate semantic types without rewriting raw files or the modeling data.
    semantic = small[['unit','cycle','Fc','hs','RUL']].copy()
    semantic['unit'] = semantic['unit'].astype('int64')
    semantic['cycle'] = semantic['cycle'].astype('int64')
    semantic['RUL'] = semantic['RUL'].astype('int64')
    semantic['Fc'] = semantic['Fc'].astype(pd.CategoricalDtype(categories=[1,2,3], ordered=True))
    semantic['hs'] = semantic['hs'].astype(pd.CategoricalDtype(categories=[0,1], ordered=False))
    print(semantic.dtypes.rename('semantic pandas dtype').to_frame())
    print('Fc ordered:', semantic.Fc.cat.ordered, '· hs ordered:', semantic.hs.cat.ordered)
    print('An integer unit ID remains nominal even after casting.')

    overview = engines.groupby(['dataset','partition'], as_index=False).agg(
        engines=('unit','nunique'), flights=('cycles','sum'), readings=('readings','sum'),
        min_lifetime=('cycles','min'), max_lifetime=('cycles','max'))
    print(overview)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.7))
    for ax, (ds, rows) in zip(axes, engines.groupby('dataset')):
        colors = ['#386757' if p == 'dev' else '#c3441f' for p in rows.partition]
        ax.bar(rows.unit.astype(str), rows.cycles, color=colors)
        ax.set(title=f'{ds}: observed engine lifetimes', xlabel='Engine ID (scoped to dataset)', ylabel='Distinct flight cycles')
        ax.text(.02,.97,'Green: development · Orange: test', transform=ax.transAxes, va='top', fontsize=9)
    save_figure(fig, 'engine_lifetimes')

    print(stats[(stats.partition=='dev') & stats.group.isin(['W','X_s','Y'])][
        ['dataset','group','feature','rows','missing','infinite','minimum','maximum','mean','std']])
    constant = stats[(stats.minimum == stats.maximum)]
    print(constant[['dataset','partition','group','feature','minimum']])

    print(consistency)
    assert consistency.rul_formula_violations.sum() == 0, 'Investigate target formula before proceeding'
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.7))
    for ax, ds in zip(axes, sorted(cycles.dataset.unique())):
        for unit, rows in cycles[(cycles.dataset==ds) & (cycles.partition=='dev')].groupby('unit'):
            ax.plot(rows.cycle, rows.RUL_min, label=f'Unit {unit}', linewidth=1.6)
        ax.set(title=f'{ds}: development label trajectories', xlabel='Flight cycle', ylabel='RUL [flight cycles]')
        ax.legend(ncol=2, fontsize=8)
    save_figure(fig, 'rul_trajectories')
    # Choose a real example automatically, avoiding an assumed engine ID.
    example = cycles[(cycles.dataset=='DS01') & (cycles.partition=='dev')].iloc[0]
    last_cycle = cycles[(cycles.dataset==example.dataset) & (cycles.unit==example.unit)].cycle.max()
    print(f'Example: DS01 unit {int(example.unit)}, cycle {int(example.cycle)}: '
          f'last cycle {last_cycle} − current cycle {int(example.cycle)} = RUL {int(example.RUL_min)}.')

    flight, flight_unit, flight_cycle = first_flight(PATHS[0])
    fig, axes = plt.subplots(2, 2, figsize=(12, 6))
    for ax, feature, unit in zip(axes.flat, ['alt','Mach','TRA','T2'], ['ft','dimensionless','%','°R']):
        ax.plot(np.arange(len(flight)), flight[feature], linewidth=1)
        ax.set(title=feature, xlabel='Ordered reading index in flight', ylabel=unit)
    fig.suptitle(f'DS01 development · unit {flight_unit} · cycle {flight_cycle} · {len(flight):,} readings', y=1.03)
    save_figure(fig, 'single_flight')

    development = sample[sample.partition=='dev'].copy()
    fig, axes = plt.subplots(2, 2, figsize=(12, 6))
    for ax, feature in zip(axes.flat, ['alt','Mach','TRA','T2']):
        for ds, rows in development.groupby('dataset'):
            ax.hist(rows[feature], bins=35, density=True, histtype='step', linewidth=1.6, label=ds)
        ax.set(xlabel=feature, ylabel='Sample density'); ax.legend(fontsize=8)
    save_figure(fig, 'operating_distributions')
    print(engines[['dataset','partition','unit','flight_class','readings','cycles']])
    class_coverage = engines.groupby(['dataset','partition','flight_class']).size().rename('engine_count').reset_index()
    print(class_coverage)

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.3))
    for ax, sensor in zip(axes, ['T48','Nc','Wf']):
        for unit, rows in cycles[(cycles.dataset=='DS01') & (cycles.partition=='dev')].groupby('unit'):
            values=rows[sensor + '_mean']
            z=(values-values.mean()) / values.std() if values.std() > 0 else values*0
            ax.plot(rows.cycle, z, label=f'Unit {unit}', linewidth=1.1, alpha=.8)
        ax.set(title=sensor, xlabel='Flight cycle', ylabel='Within-engine standardized cycle mean')
    axes[-1].legend(ncol=2, fontsize=8)
    save_figure(fig, 'sensor_cycle_trends')

    candidate_columns = dictionary.loc[dictionary.group.isin(['W','X_s']), 'feature'].tolist()
    corr = development[development.dataset=='DS01'][candidate_columns + ['RUL']].corr()
    fig, ax = plt.subplots(figsize=(10, 8))
    image = ax.imshow(corr, cmap='RdBu_r', vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=90)
    ax.set_yticks(range(len(corr)), corr.index)
    ax.set_title('DS01 · Pearson correlation · evenly spaced development sample')
    fig.colorbar(image, ax=ax, label='Pearson r', shrink=.8)
    save_figure(fig, 'development_correlation')
    corr.to_csv(RESULTS / 'ds01_development_sample_correlations.csv')

    outliers = outlier_screen(sample)
    print(outliers.sort_values('flagged_pct', ascending=False).head(15))
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    for ax, feature in zip(axes, ['Wf','T48']):
        data=[rows[feature].to_numpy() for _,rows in development.groupby('dataset')]
        ax.boxplot(data, tick_labels=sorted(development.dataset.unique()), showfliers=True,
                   flierprops={'markersize':2,'alpha':.2})
        ax.set(title=f'{feature}: sampled development values', ylabel=dictionary.set_index('feature').loc[feature,'unit'])
    save_figure(fig, 'sensor_distributions')

    missing_total = int(stats.missing.sum())
    infinite_total = int(stats.infinite.sum())
    logic_columns = ['inconsistent_rul_cycles','rul_formula_violations','noncontiguous_cycles',
                     'health_switch_back','mixed_health_cycles','mixed_flight_class_cycles']
    logic_total = int(consistency[logic_columns].sum().sum())
    quality = pd.DataFrame([
     {'dimension':'Conformity','scope':'Full metadata + all auxiliary codes',
      'finding':f"Arrays aligned; invalid category codes: {int(checks.invalid_categories.sum())}; invalid IDs/cycles: {int(checks.invalid_indices.sum())}",
      'limitation':'P2 definition/unit confirmed by journal Table 5; metadata alone does not prove physical accuracy.'},
     {'dimension':'Completeness','scope':'Every numeric cell in both files',
      'finding':f'NaN: {missing_total}; infinity: {infinite_total}',
      'limitation':'Sentinel values and gaps in physical time are not established by NaN checks.'},
     {'dimension':'Uniqueness','scope':'All adjacent rows + 12,000 evenly spaced rows per partition',
      'finding':f"Adjacent exact duplicates: {int(checks.adjacent_exact_duplicates.sum())}; sampled exact duplicates: {int(checks.sample_exact_duplicates.sum())}",
      'limitation':'All non-adjacent duplicates were not exhaustively checked; repeated flight keys are valid.'},
     {'dimension':'Accuracy','scope':'Full ranges + development-sample IQR screens',
      'finding':f'{int((outliers.flagged>0).sum())} dataset-variable pairs have sampled IQR flags; no rows removed',
      'limitation':'Extreme values are not proven errors; no independent physical ground truth.'},
     {'dimension':'Timeliness','scope':'Provided sources and metadata',
      'finding':'Static simulation data; no calendar timestamp column',
      'limitation':'Current Kaggle metadata recorded in reports/results/source_metadata.json; original download-version match and operational relevance are unvalidated.'},
     {'dimension':'Consistency','scope':'All engine-flight aggregates + full auxiliary scan',
      'finding':f'Engine overlap: {overlap}; cycle/label/health checks flagged: {logic_total}',
      'limitation':'Both partitions were inspected for understanding; keep test data out of later tuning.'},
    ])
    print(quality)
    print('Cycle-order reversals within a unit:', int(checks.within_unit_cycle_reversals.sum()))
    print('Audit coverage:', int(stats.rows.sum()), 'numeric cells across', int(checks.rows.sum()), 'readings')

    manifest = source_manifest(PATHS)
    for name, table in [('inventory',inventory), ('statistics',stats), ('cycles',cycles),
                        ('engines',engines), ('checks',checks), ('consistency',consistency),
                        ('outlier_screen',outliers), ('quality',quality), ('overview',overview)]:
        table.to_csv(RESULTS / f'{name}.csv', index=False)
    summary = dict(analysis_date=ANALYSIS_DATE, files=manifest, environment=versions,
                   configuration={'chunk_rows':CHUNK_ROWS, 'sample_rows_per_partition':SAMPLE_ROWS,
                                  'sampling':'deterministic evenly spaced by original row index'},
                   overview=json.loads(overview.to_json(orient='records')),
                   checks=json.loads(checks.to_json(orient='records')),
                   quality=json.loads(quality.to_json(orient='records')),
                   totals={'readings':int(checks.rows.sum()),'numeric_cells':int(stats.rows.sum()),
                           'engines':len(engines),'flights':len(cycles),
                           'missing':missing_total,'infinite':infinite_total,
                           'adjacent_exact_duplicates':int(checks.adjacent_exact_duplicates.sum()),
                           'sample_exact_duplicates':int(checks.sample_exact_duplicates.sum()),
                           'cycle_logic_flags':logic_total},
                   test_engine_overlap=overlap,
                   limitations=['No global non-adjacent duplicate proof', 'No physical accuracy validation',
                                'No explicit timestamps', 'Cross-subset independence unresolved',
                                'Original download version not independently matched; current Kaggle metadata recorded separately',
                                'No trained models or prediction metrics'])
    (RESULTS / 'task3_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    (RESULTS / 'environment.json').write_text(json.dumps(versions, indent=2) + '\n')
    print('Exported evidence to', RESULTS.relative_to(root))
    print(pd.DataFrame(manifest))


def run_task4(root, raw_dir):
    """Build and validate a versioned, model-ready flight dataset."""
    pd.set_option('display.max_rows',60)
    plt.rcParams.update({'figure.figsize':(11,4.6), 'figure.dpi':110,
                         'axes.spines.top':False,'axes.spines.right':False,
                         'axes.prop_cycle':plt.cycler(color=['#386757','#c3441f','#b38b48','#617f98'])})
    config = PREPROCESSING_CONFIG
    print(pd.Series(config, name='chosen policy').to_frame())

    units=pd.DataFrame([{'raw_channel':k,'prepared_stem':v[0],'physical_unit':v[1],'factor':v[2]}
                        for k,v in CHANNELS.items()])
    print(units)
    print('Worked unit example, not a measurement: 540 °R =', 540*5/9, 'K')

    version_dir, manifest = prepare_data(root, raw_dir)
    assert verify_version(version_dir)['version_id'] == manifest['version_id']
    features=pd.read_csv(version_dir/'flights_features.csv')
    catalog=pd.read_csv(version_dir/'feature_catalog.csv')
    cleaning=pd.read_csv(version_dir/'cleaning_audit.csv')
    split_summary=pd.read_csv(version_dir/'split_summary.csv')
    engine_splits=pd.read_csv(version_dir/'engine_splits.csv')
    imputation=pd.read_csv(version_dir/'imputation_parameters.csv')
    scaling=pd.read_csv(version_dir/'scaling_parameters.csv')
    print('Version:',manifest['version_id'])
    print('Local directory:',version_dir.relative_to(root))
    print(cleaning)
    print(split_summary)
    print(engine_splits)

    comparison=pd.DataFrame([
        {'stage':'raw readings','rows':manifest['raw_readings'],'columns_or_role':'47 stored fields across six blocks'},
        {'stage':'integrated flight table','rows':manifest['processed_flights'],'columns_or_role':'45 numeric candidates + metadata + RUL'},
        *[{'stage':split+' model matrix','rows':shape[0],'columns_or_role':str(shape[1])+' finite model columns'}
          for split,shape in manifest['matrix_shapes'].items()],
        {'stage':'quarantined flights','rows':manifest['quarantined_flights'],'columns_or_role':'retained locally; no fitting or evaluation'}])
    print(comparison)
    print('Raw invalid/non-finite predictor cells:',manifest['predictor_nonfinite'])
    print('Physically impossible predictor cells:',manifest['impossible_predictor_values'])
    print('Raw readings deleted:',manifest['readings_removed'])
    comparison.to_csv(root/'reports/results/task4/raw_processed_comparison.csv', index=False)

    print(catalog)
    print('Families:')
    print(catalog.groupby('family').size().rename('feature_count').to_frame())
    example=features[(features.dataset=='DS01')&(features.unit==1)].head(5)
    print(example[['dataset','unit','cycle','RUL','T48_K_mean','T48_K_std','T48_K_trailing3','T48_K_delta_prev']])
    # This calculation looks backward only; no centered window, backward fill,
    # final-lifetime normalization, or future RUL is used as a feature.
    assert pd.isna(example.iloc[0].T48_K_delta_prev)
    assert np.isclose(example.iloc[2].T48_K_trailing3,example.iloc[:3].T48_K_mean.mean())

    pipeline=joblib.load(version_dir/'preprocessor.joblib')
    # Loading is from the locally created, hash-verified artifact.
    print(pipeline)
    print(imputation[imputation.missing_all>0])
    print(scaling.head(12))
    print('Missing numeric cells before imputation:',manifest['missing_numeric_features'])
    print('Missingness indicators:',manifest['learned_missing_indicators'])
    print('Maximum absolute numeric TRAIN column mean after scaling:',manifest['fit_numeric_max_abs_mean'])

    X_train=pd.read_csv(version_dir/'X_train.csv')
    X_validation=pd.read_csv(version_dir/'X_validation.csv')
    X_test=pd.read_csv(version_dir/'X_test.csv')
    y_train=pd.read_csv(version_dir/'y_train.csv')['RUL']
    for split in ['train','validation','test']:
        X=pd.read_csv(version_dir/f'X_{split}.csv')
        y=pd.read_csv(version_dir/f'y_{split}.csv')
        rows=pd.read_csv(version_dir/f'rows_{split}.csv')
        assert len(X)==len(y)==len(rows)
        assert np.isfinite(X.to_numpy()).all()
        assert len(X.columns)==manifest['model_columns']
    print('All model matrices finite; row metadata and targets align.')
    print(X_train.head(3))
    baseline_columns=json.loads((version_dir/'baseline_columns.json').read_text())
    X_train_baseline=X_train[baseline_columns]
    print('Smaller baseline matrix:',X_train_baseline.shape)

    numeric=catalog.feature.tolist()
    num_pipe=pipeline.named_transformers_['numeric']
    before_medians=num_pipe.named_steps['imputer'].statistics_.copy()
    before_means=num_pipe.named_steps['scaler'].mean_.copy()
    synthetic=features[features.split=='validation'].head(1)[numeric+['dataset']].copy()
    synthetic.loc[:,'alt_m_mean']=1e12
    _ = pipeline.transform(synthetic)
    np.testing.assert_array_equal(before_medians,num_pipe.named_steps['imputer'].statistics_)
    np.testing.assert_array_equal(before_means,num_pipe.named_steps['scaler'].mean_)
    print('PASS: transforming held-out values does not refit training statistics.')

    FIGURES=root/'reports/figures'
    def save(fig,name):
        fig.tight_layout()
        fig.savefig(FIGURES/f'{name}.svg',bbox_inches='tight',metadata={'Date':None})
        plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,4.3))
    counts=features.groupby(['split','dataset']).size().unstack(fill_value=0).reindex(['train','validation','test','quarantine_test_related'])
    counts.plot.bar(stacked=True,ax=ax,color=['#386757','#c3441f'])
    ax.set(xlabel='Fixed split policy',ylabel='Completed flights',title='Task 4 · integrated flight allocation')
    ax.tick_params(axis='x',rotation=0)
    ax.set_xticklabels(['Train','Validation','Provided test','Quarantine'])
    save(fig,'task4_split_allocation')

    fig,axes=plt.subplots(1,2,figsize=(11,4.2))
    train=features[features.split=='train']
    axes[0].hist(train.T48_K_mean,bins=25,color='#386757')
    axes[0].set(title='Before standardization',xlabel='T48 flight mean [K]',ylabel='Training flights')
    axes[1].hist(X_train['numeric__T48_K_mean'],bins=25,color='#c3441f')
    axes[1].set(title='After training-only standardization',xlabel='Training z-score (dimensionless)',ylabel='Training flights')
    save(fig,'task4_scaling')

    fig,ax=plt.subplots(figsize=(10,4.2))
    history=features[(features.dataset=='DS01')&(features.unit==1)]
    ax.plot(history.cycle,history.T48_K_mean,label='Current flight mean',alpha=.6,linewidth=1)
    ax.plot(history.cycle,history.T48_K_trailing3,label='Current + up to two prior flights',linewidth=2)
    ax.set(title='DS01 unit 1 · a causal rolling feature',xlabel='Completed flight cycle',ylabel='T48 mean [K]')
    ax.legend();save(fig,'task4_causal_history')

    print(pd.DataFrame(manifest['raw_files']))
    print(pd.DataFrame(manifest['artifacts']))
    print('Complete local modeling dataset:',version_dir)
    print('Version checksum verification:',verify_version(version_dir)['version_id'])
    print('Preparation only: no RUL model has been fitted.')


def run_task5(root):
    """Reproduce training-only descriptive charts and findings."""
    SOURCE = 'reconstructed'
    all_flights, provenance = load_flights(root, SOURCE)
    train=all_flights.loc[all_flights.split=='train'].copy()
    validation=all_flights.loc[all_flights.split=='validation'].copy()
    assert set(train.conservative_group).isdisjoint(validation.conservative_group)
    figdir=root/'reports/figures/task5';outdir=root/'reports/results/task5'
    figdir.mkdir(parents=True,exist_ok=True);outdir.mkdir(parents=True,exist_ok=True)
    sensors=['T48_K_mean','Nc_rpm_mean','Wf_kg_s_mean']
    conditions=['alt_m_mean','Mach_mean','TRA_pct_mean']
    plt.rcParams.update({'figure.dpi':110,'axes.spines.top':False,'axes.spines.right':False})
    print('Input:',provenance['description'])
    print('Training flights:',len(train),'source histories:',train.engine_id.nunique(),
          'conservative groups:',train.conservative_group.nunique())
    (outdir/'analysis_provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    print(train[['dataset','engine_id','cycle','RUL']].head())

    summary=train[["RUL",*sensors,*conditions]].describe(percentiles=[.1,.25,.5,.75,.9]).T
    summary.to_csv(outdir/"train_descriptive_statistics.csv")
    print(summary)
    per_engine=train.groupby(["dataset","engine_id"],observed=True).agg(flights=("RUL","size"),max_RUL=("RUL","max"),min_RUL=("RUL","min")).reset_index()
    per_engine.to_csv(outdir/"train_engine_counts.csv",index=False)
    print(per_engine)
    fig,ax=plt.subplots(figsize=(8,4))
    ax.hist(train.RUL,bins=24,color="#287b75",edgecolor="white")
    ax.set(xlabel="RUL (flight cycles)",ylabel="Training flights",title="Training RUL distribution")
    fig.tight_layout()
    fig.savefig(figdir/"01_train_rul_histogram.svg",metadata={"Date":None})
    fig.savefig(figdir/"01_train_rul_histogram.png",dpi=180)
    plt.close(fig)

    fig,axes=plt.subplots(1,3,figsize=(15,4))
    for ax,feature in zip(axes,sensors):
        for eid,g in train.groupby("engine_id"):
            g=g.sort_values("cycle")
            ax.plot(g.cycle,g[feature],alpha=.75,lw=1,label=eid)
        ax.set(xlabel="Engine flight cycle",ylabel=feature,title=feature)
    axes[-1].legend(fontsize=6,ncol=2)
    fig.suptitle("Training engine sensor trajectories")
    fig.tight_layout()
    fig.savefig(figdir/"02_sensor_trajectories.svg",bbox_inches="tight",metadata={"Date":None})
    fig.savefig(figdir/"02_sensor_trajectories.png",bbox_inches="tight",dpi=180)
    plt.close(fig)

    features=["RUL",*sensors,*conditions,"T48_K_delta_prev","Nc_rpm_delta_prev","Wf_kg_s_delta_prev"]
    corr=train[features].corr(numeric_only=True)
    corr.to_csv(outdir/"train_correlation_matrix.csv")
    fig,ax=plt.subplots(figsize=(9,7))
    im=ax.imshow(corr,vmin=-1,vmax=1,cmap="coolwarm")
    ax.set_xticks(range(len(features)),features,rotation=75,ha="right")
    ax.set_yticks(range(len(features)),features)
    fig.colorbar(im,ax=ax,label="Pearson r")
    fig.tight_layout()
    fig.savefig(figdir/"03_train_correlation_heatmap.svg",bbox_inches="tight",metadata={"Date":None})
    fig.savefig(figdir/"03_train_correlation_heatmap.png",bbox_inches="tight",dpi=180)
    plt.close(fig)
    rows=[]
    for eid,g in train.groupby("engine_id"):
        for sensor in sensors:
            rows.append({"engine_id":eid,"sensor":sensor,"r_with_RUL":g[["RUL",sensor]].corr().iloc[0,1]})
    engine_corr=pd.DataFrame(rows)
    engine_corr.to_csv(outdir/"train_per_engine_correlations.csv",index=False)
    print(engine_corr.pivot(index="engine_id",columns="sensor",values="r_with_RUL"))

    train["life_stage"]=pd.cut(train.RUL,[-1,20,50,np.inf],labels=["Late","Middle","Early"])
    medians=train.groupby(["dataset","engine_id","life_stage"],observed=True)[sensors].median().reset_index()
    medians.to_csv(outdir/"train_life_stage_engine_medians.csv",index=False)
    fig,axes=plt.subplots(1,3,figsize=(14,4))
    for ax,sensor in zip(axes,sensors):
        vals=[medians.loc[medians.life_stage==s,sensor].dropna() for s in ["Late","Middle","Early"]]
        ax.boxplot(vals,tick_labels=["Late","Middle","Early"])
        ax.set(xlabel="Historical RUL stage",ylabel=sensor,title=sensor)
    fig.suptitle("Engine-level median sensor values by retrospective life stage")
    fig.tight_layout()
    fig.savefig(figdir/"04_life_stage_sensor_boxplots.svg",bbox_inches="tight",metadata={"Date":None})
    fig.savefig(figdir/"04_life_stage_sensor_boxplots.png",bbox_inches="tight",dpi=180)
    plt.close(fig)

    fig,axes=plt.subplots(1,3,figsize=(14,4))
    for ax,feature in zip(axes,conditions):
        vals=[train.loc[train.life_stage==s,feature].dropna() for s in ["Late","Middle","Early"]]
        ax.boxplot(vals,tick_labels=["Late","Middle","Early"],showfliers=False)
        ax.set(xlabel="Historical RUL stage",ylabel=feature,title=feature)
    fig.suptitle("Operating conditions across historical RUL stages · flight-weighted")
    fig.tight_layout()
    fig.savefig(figdir/"05_operating_conditions.svg",bbox_inches="tight",metadata={"Date":None})
    fig.savefig(figdir/"05_operating_conditions.png",bbox_inches="tight",dpi=180)
    plt.close(fig)

    deltas=["T48_K_delta_prev","Nc_rpm_delta_prev","Wf_kg_s_delta_prev"]
    delta_summary=train[deltas].describe().T
    delta_summary.to_csv(outdir/"train_previous_flight_change_summary.csv")
    print(delta_summary)
    fig,axes=plt.subplots(1,3,figsize=(14,4))
    for ax,delta in zip(axes,deltas):
        v=train[delta].dropna()
        ax.hist(v,bins=30,color="#287b75",edgecolor="white")
        ax.set(xlabel=delta,ylabel="Training flights",title="Previous-flight change")
    fig.tight_layout()
    fig.savefig(figdir/"06_previous_flight_changes.svg",bbox_inches="tight",metadata={"Date":None})
    fig.savefig(figdir/"06_previous_flight_changes.png",bbox_inches="tight",dpi=180)
    plt.close(fig)

    info=training_insights(train)
    (outdir/'training_insights.json').write_text(json.dumps(info,indent=2)+'\n')
    print(insight_markdown(info))

    rows=[]
    for eid,g in validation.groupby("engine_id"):
        for sensor in sensors:
            rows.append({"engine_id":eid,"sensor":sensor,"r_with_RUL":g[["RUL",sensor]].corr().iloc[0,1]})
    validation_corr=pd.DataFrame(rows)
    validation_corr.to_csv(outdir/"validation_per_engine_correlations.csv",index=False)
    print(validation_corr.pivot(index="engine_id",columns="sensor",values="r_with_RUL"))

    engine_table=pd.read_csv(root/'reports/results/engines.csv')
    for column,title,filename in [('cycles','Observed engine lifetimes','engine_lifetimes'),
                                  ('healthy_cycles','Observed simulator healthy-state cycles','healthy_cycles')]:
        fig,ax=plt.subplots(figsize=(12,4.8))
        labels=engine_table.dataset+':'+engine_table.unit.astype(str)
        ax.bar(labels,engine_table[column],color=['#386757' if d=='DS01' else '#c3441f' for d in engine_table.dataset])
        ax.set(title=title,xlabel='Dataset-scoped engine history',ylabel='Flight cycles')
        ax.tick_params(axis='x',rotation=55)
        fig.tight_layout()
        fig.savefig(figdir/(filename+'.svg'),metadata={'Date':None})
        fig.savefig(figdir/(filename+'.png'),dpi=180)
        plt.close(fig)
    print('Task 5 tables and figures saved to', root/'reports')


def main():
    parser = argparse.ArgumentParser(description='Run the GR05 milestone analysis for Tasks 3–5.')
    parser.add_argument('--data-dir', type=Path, default=Path('data/raw'),
                        help='Directory containing the DS01-005 and DS02-006 HDF5 files')
    parser.add_argument('--output-dir', type=Path, default=Path('GR05-milestone-output'),
                        help='Directory for analysis tables, charts and prepared data')
    args = parser.parse_args()
    raw_dir = args.data_dir.resolve()
    output_dir = args.output_dir.resolve()

    missing = [str(raw_dir / name) for name in PREPROCESSING_CONFIG['files']
               if not (raw_dir / name).is_file()]
    if missing:
        parser.error('Place the required HDF5 files in --data-dir. Missing: ' + ', '.join(missing))

    print('Task 3 — Data understanding', flush=True)
    run_task3(output_dir, raw_dir)
    print('Task 4 — Data preparation', flush=True)
    run_task4(output_dir, raw_dir)
    print('Task 5 — Initial descriptive analysis', flush=True)
    run_task5(output_dir)
    print('Finished. Outputs:', output_dir)


if __name__ == '__main__':
    main()
