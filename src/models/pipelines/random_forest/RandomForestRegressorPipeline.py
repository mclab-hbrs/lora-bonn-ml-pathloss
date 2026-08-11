import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import ydf
from ydf.model.decision_forest_model.decision_forest_model import DecisionForestModel
from sklearn.metrics import r2_score, median_absolute_error
from src.models.common.MetricsCalculator import MetricsCalculator


class RandomForestRegressorPipeline:
    """
    Pipeline for running YDF Random Forest regression experiments over multiple hyperparameter settings.
    """

    def __init__(
            self,
            X_train: pd.DataFrame,
            y_train: pd.Series,
            X_test: pd.DataFrame,
            y_test: pd.Series,
            features: list[str],
            label: str,
            random_state: int,
    ):
        self.random_state = random_state
        self.label = label
        self.features = features

        # Data placeholders
        self.X_train = X_train
        self.y_train = y_train
        self.X_test = X_test
        self.y_test = y_test

        # Combine data for YDF training
        self.train_df = X_train.copy()
        self.train_df[self.label] = y_train
        self.test_df = X_test.copy()
        self.test_df[self.label] = y_test

        # Results storage
        # keys are strings: "n{n_estimators}_d{max_depth}_m{min_examples}"
        self.models: dict[str, DecisionForestModel] = {}
        self.preds: dict[str, np.ndarray] = {}
        self.evaluations: dict[str, object] = {}
        self.metrics: dict[str, dict[str, float]] = {}

    def fit(self):
        """Fit YDF Random Forest model with default hyperparameters."""
        if self.X_train is None or self.y_train is None:
            raise ValueError("Training data must be provided before fitting.")

        templates = ydf.RandomForestLearner.hyperparameter_templates()


        # Convert random_state to 32-bit integer for YDF compatibility
        ydf_random_seed = self.random_state % (2**30) if self.random_state is not None else None

        print(f"Random Forest seed: {ydf_random_seed}")

        # Set up YDF parameters
        params = {
            "label": self.label,
            "features": self.features,
            "task": ydf.Task.REGRESSION,
            "random_seed": ydf_random_seed,
        }

        merged_params = {**templates["better_defaultv1"], **params}
        learner = ydf.RandomForestLearner(**merged_params)
        model = learner.train(self.train_df)
        self.models["random_forest"] = model

    def predict(self):
        """Generate predictions on X_test for every fitted model."""
        if self.X_test is None:
            raise ValueError("X_test must be provided before predicting.")

        for key, model in self.models.items():
            self.preds[key] = model.predict(self.test_df)

    def evaluate(self) -> dict[str, dict[str, float]]:
        """Compute RMSE, R², and MedianAE for each hyperparameter combination. Returns dict of metrics."""
        if self.y_test is None:
            raise ValueError("y_test must be provided before evaluation.")

        for key, model in self.models.items():
            evaluation = model.evaluate(self.test_df)
            self.evaluations[key] = evaluation

            # Use MetricsCalculator for consistent metrics calculation
            y_pred = self.preds[key]
            self.metrics[key] = MetricsCalculator.calculate_regression_metrics(
                self.y_test, y_pred
            )

        return self.metrics

    def run_full_pipeline(
            self, scatter_dir: str = None, residual_dir: str = None
    ) -> dict[str, dict[str, float]]:
        """
        Convenience method: fit, predict, and evaluate.
        Returns the dict of metrics (RMSE, R², MAE, MedianAE).
        """
        self.fit()
        self.predict()
        metrics = self.evaluate()
        return metrics
