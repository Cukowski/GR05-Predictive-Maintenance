"""Shared no-sensor benchmarks for the toy fleet and Task 4 flight data."""

import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin


class MeanBaseline(RegressorMixin, BaseEstimator):
    """Predict the average training RUL for each flight."""

    def fit(self, X, y):
        self.mean_ = float(np.mean(y))
        return self

    def predict(self, X):
        return np.full(len(X), self.mean_)


class AgeBaseline(RegressorMixin, BaseEstimator):
    """Subtract current age from the flight-weighted training lifetime."""

    def __init__(self, cycle_col="cycle"):
        self.cycle_col = cycle_col

    def fit(self, X, y):
        lifetime = X[self.cycle_col].to_numpy() + np.asarray(y)
        self.mean_life_ = float(np.mean(lifetime))
        return self

    def predict(self, X):
        return np.maximum(self.mean_life_ - X[self.cycle_col].to_numpy(), 0)
