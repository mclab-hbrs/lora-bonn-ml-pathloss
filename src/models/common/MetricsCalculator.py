import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error, r2_score, median_absolute_error, mean_absolute_error
from typing import Dict, Union


class MetricsCalculator:
    """
    Utility class for calculating regression metrics across different ML pipelines.
    Provides standardized metric calculation with strict error handling.
    """

    @staticmethod
    def calculate_regression_metrics(
        y_true: Union[pd.Series, np.ndarray], 
        y_pred: Union[pd.Series, np.ndarray]
    ) -> Dict[str, float]:
        """
        Calculate standard regression metrics: RMSE, R², MAE, and MedianAE.
        
        Args:
            y_true: True target values
            y_pred: Predicted values
            
        Returns:
            Dictionary containing 'rmse', 'r2', 'mae', and 'median_ae' metrics
            
        Raises:
            ValueError: If inputs contain NaN values or have mismatched lengths
        """
        # Convert to numpy arrays if needed
        if isinstance(y_true, pd.Series):
            y_true = y_true.values
        if isinstance(y_pred, pd.Series):
            y_pred = y_pred.values
            
        # Strict validation - fail if any issues
        if len(y_true) != len(y_pred):
            raise ValueError(f"Length mismatch: y_true has {len(y_true)} elements, y_pred has {len(y_pred)}")
            
        if np.any(pd.isna(y_true)):
            raise ValueError("y_true contains NaN values")
            
        if np.any(pd.isna(y_pred)):
            raise ValueError("y_pred contains NaN values")
            
        if len(y_true) == 0:
            raise ValueError("Cannot calculate metrics on empty arrays")
        
        # Calculate metrics
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        r2 = r2_score(y_true, y_pred)
        mae = mean_absolute_error(y_true, y_pred)
        median_ae = median_absolute_error(y_true, y_pred)
        
        return {
            'rmse': rmse,
            'r2': r2,
            'mae': mae,
            'median_ae': median_ae
        }

    @staticmethod
    def calculate_metrics_for_multiple_models(
        y_true: Union[pd.Series, np.ndarray],
        predictions_dict: Dict[str, np.ndarray]
    ) -> Dict[str, Dict[str, float]]:
        """
        Calculate metrics for multiple models/predictions at once.
        
        Args:
            y_true: True target values
            predictions_dict: Dictionary mapping model names to prediction arrays
            
        Returns:
            Dictionary mapping model names to their metrics dictionaries
        """
        metrics_dict = {}
        
        for model_name, y_pred in predictions_dict.items():
            metrics_dict[model_name] = MetricsCalculator.calculate_regression_metrics(
                y_true, y_pred
            )
            
        return metrics_dict