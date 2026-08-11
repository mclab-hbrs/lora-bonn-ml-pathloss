from typing import Dict, List

import numpy as np
import pandas as pd

from src.models.common.MetricsCalculator import MetricsCalculator


class TraditionalPropagationPipeline:
    """
    Pipeline for calculating path loss using classic propagation models.
    Supports multiple models including log-distance, empirical models, and optimized parameters.
    """

    def __init__(
        self,
        X_test: pd.DataFrame,
        y_test: pd.Series,
        models: List[str],
        lora_freq: float,
        eirp_and_rx_gain_loss: float,
        sensor_height: float,
    ):
        self.X_test = X_test
        self.y_test = y_test
        
        # RF parameters
        self.lora_freq = lora_freq
        self.eirp_and_rx_gain_loss = eirp_and_rx_gain_loss
        self.sensor_height = sensor_height
        
        self.models = models
        
        # Results storage
        self.predictions: Dict[str, np.ndarray] = {}
        self.metrics: Dict[str, Dict[str, float]] = {}

    def log_distance_path_loss(self, distance: np.ndarray, pl0: float, n: float) -> np.ndarray:
        """Log-distance path loss model."""
        return pl0 + 10 * n * np.log10(distance)

    def _calculate_ldpl_dortmund(self, data: pd.DataFrame) -> np.ndarray:
        """Log-distance path loss model with Dortmund parameters."""
        distance_km = data['distance_to_gateway'] / 1000
        return self.log_distance_path_loss(distance_km, 132.25, 2.65)

    def _calculate_ldpl_bonn(self, data: pd.DataFrame) -> np.ndarray:
        """Log-distance path loss model with Bonn parameters."""
        distance_km = data['distance_to_gateway'] / 1000
        return self.log_distance_path_loss(distance_km, 132.41, 1.58)

    def _calculate_ldpl_oulu(self, data: pd.DataFrame) -> np.ndarray:
        """Log-distance path loss model with Oulu parameters."""
        distance_km = data['distance_to_gateway'] / 1000
        return self.log_distance_path_loss(distance_km, 128.95, 2.32)

    def _calculate_ldpl_ghent(self, data: pd.DataFrame) -> np.ndarray:
        """Log-distance path loss model with Ghent parameters."""
        distance_m = data['distance_to_gateway']
        return self.log_distance_path_loss(distance_m, 74.85, 2.75)

    def _calculate_beirut(self, data: pd.DataFrame) -> np.ndarray:
        """Beirut empirical model."""
        distance_km = data['distance_to_gateway'] / 1000
        antenna_height = data.get('antenna_height', 10)  # Default 10m if not available
        
        return (10 * 4.18 * np.log10(distance_km) + 120.86 - 
                6.3 * np.log10(antenna_height))

    def _calculate_okumura_hata(self, data: pd.DataFrame) -> np.ndarray:
        """Okumura-Hata model."""
        distance_km = data['distance_to_gateway'] / 1000
        antenna_height = data.get('antenna_height', 10)  # Default 10m if not available
        
        return (69.55 + 26.16 * np.log10(self.lora_freq) - 
                13.82 * np.log10(antenna_height) -
                (0.8 + (1.1 * np.log10(self.lora_freq) - 0.7) * self.sensor_height - 
                 1.56 * np.log10(self.lora_freq)) +
                (44.9 - 6.55 * np.log10(antenna_height)) * np.log10(distance_km))

    def _calculate_winnerplus(self, data: pd.DataFrame) -> np.ndarray:
        """Winner+ model."""
        distance_m = data['distance_to_gateway']
        antenna_height = data.get('antenna_height', 10)  # Default 10m if not available
        
        return ((44.9 - 6.55 * np.log10(antenna_height)) * np.log10(distance_m) +
                5.83 * np.log10(antenna_height) + 16.33 + 
                26.16 * np.log10(self.lora_freq / 1000))

    def predict(self) -> Dict[str, np.ndarray]:
        """Calculate path loss predictions for all models."""
        if self.X_test is None:
            raise ValueError("Test data must be provided for predictions.")
        
        # Check required columns for all models
        required_cols = ['distance_to_gateway']
        
        # Check if models requiring antenna_height are selected
        models_needing_antenna = ['beirut', 'okumura_hata', 'winnerplus']
        if any(model in self.models for model in models_needing_antenna):
            required_cols.append('antenna_height')
        
        missing_cols = [col for col in required_cols if col not in self.X_test.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns for selected models: {missing_cols}")
        
        test_data = self.X_test.copy()
        
        for model in self.models:
            if model == "ldpl_dortmund":
                self.predictions[model] = self._calculate_ldpl_dortmund(test_data)
            elif model == "ldpl_bonn":
                self.predictions[model] = self._calculate_ldpl_bonn(test_data)
            elif model == "ldpl_oulu":
                self.predictions[model] = self._calculate_ldpl_oulu(test_data)
            elif model == "ldpl_ghent":
                self.predictions[model] = self._calculate_ldpl_ghent(test_data)
            elif model == "beirut":
                self.predictions[model] = self._calculate_beirut(test_data)
            elif model == "okumura_hata":
                self.predictions[model] = self._calculate_okumura_hata(test_data)
            elif model == "winnerplus":
                self.predictions[model] = self._calculate_winnerplus(test_data)
            else:
                print(f"Warning: Unknown model '{model}' skipped")
        
        return self.predictions

    def evaluate(self) -> Dict[str, Dict[str, float]]:
        """Evaluate all model predictions against ground truth and calculate RMSE, R², and MedianAE."""
        if self.y_test is None:
            raise ValueError("Ground truth data must be provided for evaluation.")
        
        if not self.predictions:
            self.predict()
        
        self.metrics = MetricsCalculator.calculate_metrics_for_multiple_models(
            self.y_test, self.predictions
        )
        
        return self.metrics

    def run_full_pipeline(self) -> Dict[str, Dict[str, float]]:
        """Run the complete pipeline: predict and evaluate, return metrics for each model."""
        self.predict()
        return self.evaluate()
    