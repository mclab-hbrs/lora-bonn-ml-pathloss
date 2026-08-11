import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error, r2_score, median_absolute_error
from typing import Dict, List
from src.models.common.MetricsCalculator import MetricsCalculator


class SignalServerLookupPipeline:
    """
    Pipeline for looking up pre-calculated propagation model predictions.
    Uses hash values to match test data with pre-calculated results.
    """

    def __init__(
        self,
        X_test: pd.DataFrame,
        y_test: pd.Series,
        lookup_file_path: str,
        models: List[str],
        hash_column: str,
    ):
        self.X_test = X_test
        self.y_test = y_test
        self.lookup_file_path = lookup_file_path
        self.hash_column = hash_column
        
        self.models = models
        
        # Results storage
        self.lookup_df = None
        self.predictions: Dict[str, np.ndarray] = {}
        self.metrics: Dict[str, Dict[str, float]] = {}
        
        # Load lookup data
        self._load_lookup_data()

    def _load_lookup_data(self):
        """Load the lookup data from CSV file."""
        try:
            self.lookup_df = pd.read_csv(self.lookup_file_path)
            print(f"Loaded lookup data with {len(self.lookup_df)} rows")
            print(f"Available columns: {list(self.lookup_df.columns)}")
        except FileNotFoundError:
            raise FileNotFoundError(f"Lookup file not found: {self.lookup_file_path}")
        except Exception as e:
            raise Exception(f"Error loading lookup file: {e}")

    def predict(self):
        """Generate predictions for each propagation model by looking up hash values."""
        if self.X_test is None:
            raise ValueError("X_test must be provided before predicting.")
        
        if self.hash_column not in self.X_test.columns:
            raise ValueError(f"Hash column '{self.hash_column}' not found in X_test")
        
        # Merge test data with lookup data on hash
        merged_df = pd.merge(
            self.X_test, 
            self.lookup_df, 
            on=self.hash_column, 
            how="left"
        )
        
        # Check for missing matches
        missing_matches = merged_df[self.models].isnull().any(axis=1).sum()
        if missing_matches > 0:
            raise ValueError(f"Error: {missing_matches} test samples have no lookup matches")
        
        # Extract predictions for each model
        for model in self.models:
            if model in merged_df.columns:
                self.predictions[model] = merged_df[model].values
            else:
                raise ValueError(f"Model '{model}' not found in lookup data")

    def evaluate(self) -> Dict[str, Dict[str, float]]:
        """Compute RMSE, R², and MedianAE for each propagation model. Returns dict of metrics."""
        if self.y_test is None:
            raise ValueError("y_test must be provided before evaluation.")
        
        if not self.predictions:
            raise RuntimeError("You must run predict() first.")
        
        for model, y_pred in self.predictions.items():
            # Check for NaN values - fail if any found (strict validation)
            if pd.isna(y_pred).any():
                raise ValueError(f"Model {model} contains NaN predictions")
            
            self.metrics[model] = MetricsCalculator.calculate_regression_metrics(
                self.y_test, y_pred
            )
        
        return self.metrics

    def run_full_pipeline(self) -> Dict[str, Dict[str, float]]:
        """
        Convenience method: predict and evaluate.
        Returns the dict of metrics (RMSE, R², MedianAE).
        """
        self.predict()
        metrics = self.evaluate()
        return metrics