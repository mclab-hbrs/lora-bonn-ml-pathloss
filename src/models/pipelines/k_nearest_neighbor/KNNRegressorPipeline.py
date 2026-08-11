import numpy as np
import pandas as pd
from sklearn.neighbors import KNeighborsRegressor

from src.models.common.MetricsCalculator import MetricsCalculator


class KNNRegressorPipeline:
    """
    Pipeline for running KNN regression experiments over multiple k and weight settings.
    """

    def __init__(
        self,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_test: pd.DataFrame,
        y_test: pd.Series,
        features: list[str],
        n_neighbors: int | list[int],
        weights: list[str],
        algorithm: str
    ):
        # Wrap single int into list
        if isinstance(n_neighbors, int):
            self.n_neighbors_list = [n_neighbors]
        else:
            self.n_neighbors_list = list(n_neighbors)

        self.weights = weights
        self.algorithm = algorithm
        
        # Feature selection
        self.features = features

        # Data placeholders with feature selection
        self.X_train = X_train[self.features]
        self.y_train = y_train
        self.X_test = X_test[self.features]
        self.y_test = y_test

        # Results storage
        # keys are strings: "k{k}_w{weight}"
        self.models: dict[str, KNeighborsRegressor] = {}
        self.preds: dict[str, np.ndarray] = {}
        self.metrics: dict[str, dict[str, float]] = {}

    def fit(self):
        """Fit KNN models for every combination of k and weight."""
        if self.X_train is None or self.y_train is None:
            raise ValueError("Training data must be provided before fitting.")

        for k in self.n_neighbors_list:
            for w in self.weights:
                model_key = f"k{k}_w{w}"
                model = KNeighborsRegressor(
                    n_neighbors=k,
                    weights=w,
                    algorithm=self.algorithm,
                )
                model.fit(self.X_train, self.y_train.values)
                self.models[model_key] = model

    def predict(self):
        """Generate predictions on X_test for every fitted model."""
        if self.X_test is None:
            raise ValueError("X_test must be provided before predicting.")

        for model_key, model in self.models.items():
            self.preds[model_key] = model.predict(self.X_test)

    def evaluate(self) -> dict[str, dict[str, float]]:
        """Compute RMSE, R², and MedianAE for each model. Returns dict of metrics."""
        if self.y_test is None:
            raise ValueError("y_test must be provided before evaluation.")

        self.metrics = MetricsCalculator.calculate_metrics_for_multiple_models(
            self.y_test, self.preds
        )

        return self.metrics

    def run_full_pipeline(
        self, scatter_dir: str = None, residual_dir: str = None
    ) -> dict[str, dict[str, float]]:
        """
        Convenience method: fit, predict, and evaluate.
        Returns the dict of metrics (RMSE, R², MedianAE).
        """
        self.fit()
        self.predict()
        metrics = self.evaluate()
        return metrics
