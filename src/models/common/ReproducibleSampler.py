"""
Helper class for reproducible data operations using high-entropy seeds.
"""

import json
import logging
import platform
import secrets
import datetime
from typing import Dict, Any, Optional
from pathlib import Path

import numpy as np
import pandas as pd

from src.config.paths import get_data_path


class ReproducibleSampler:
    """Helper class for reproducible data splitting using high-entropy seeds."""
    
    def __init__(self, experiment_name: str, base_results_dir: str = None):
        self.experiment_name = experiment_name
        self.seed = secrets.randbits(128)
        self.rng = np.random.default_rng(self.seed)
        self.timestamp = datetime.datetime.now().isoformat()

        print(f"Experiment Sampler Seed : {self.seed}")

        # Create directory for this run using the seed as directory name
        if base_results_dir is None:
            self.base_results_dir = get_data_path("src/data/results")
        else:
            self.base_results_dir = Path(base_results_dir)
        self.run_dir = self.base_results_dir / f"{self.seed}"
        self.run_dir.mkdir(parents=True, exist_ok=True)
        
        logging.info(f"Created run directory: {self.run_dir}")
        
        # Save last experiment directory to file
        self._save_last_experiment_dir()
        
    def train_test_split(self, data: pd.DataFrame, test_size: float = 0.25) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Split data into train and test sets using RNG generator.
        
        Args:
            data: DataFrame to split
            test_size: Proportion of data to use for testing (0.0 to 1.0)
            
        Returns:
            Tuple of (train_df, test_df)
        """
        shuffled_data = data.sample(frac=1, random_state=self.rng)
        split_idx = int(len(shuffled_data) * (1 - test_size))
        train_df = shuffled_data.iloc[:split_idx].reset_index(drop=True)
        test_df = shuffled_data.iloc[split_idx:].reset_index(drop=True)
        
        return train_df, test_df

    def get_seed(self) -> int:
        return self.seed
    
    def log_experiment_info(self, additional_params: Optional[Dict[str, Any]] = None):
        """Log experiment configuration, seed, and environment information comprehensively."""
        log_info = {
            'experiment_name': self.experiment_name,
            'seed': self.seed,
            'timestamp': self.timestamp,
            'run_directory': str(self.run_dir),
            'numpy_version': np.__version__,
            'python_version': platform.python_version(),
            'platform': platform.platform(),
            'machine': platform.machine(),
            'processor': platform.processor(),
            'system': platform.system(),
            'release': platform.release(),
            'seed_bits': 128,
            'seed_purpose': 'High-entropy seed for ML experiment reproducibility',
            'additional_params': additional_params or {}
        }
        logging.info(f"Experiment configured: {log_info}")

        # Save experiment info to run directory
        experiment_file = self.run_dir / "experiment_info.json"
        with open(experiment_file, 'w') as f:
            json.dump(log_info, f, indent=2)
            
        logging.info(f"Experiment information saved to: {experiment_file}")
    
    def get_run_directory(self) -> Path:
        """Get the directory path for this run."""
        return self.run_dir
    
    def save_file_to_run_dir(self, filename: str, content: str = None, df: pd.DataFrame = None):
        """Save a file to the run directory.
        
        Args:
            filename: Name of the file to save
            content: String content to save (for text files)
            df: DataFrame to save (for CSV files)
        """
        file_path = self.run_dir / filename
        
        if df is not None:
            df.to_csv(file_path, index=False)
        elif content is not None:
            with open(file_path, 'w') as f:
                f.write(content)
        else:
            raise ValueError("Either content or df must be provided")
            
        logging.info(f"Saved file to: {file_path}")
        return file_path
    
    def _save_last_experiment_dir(self):
        """Save the last experiment directory to a tracking file."""
        tracking_file = self.base_results_dir / "last_experiment.txt"
        with open(tracking_file, 'w') as f:
            f.write(self.run_dir.name)
        logging.info(f"Saved last experiment directory to: {tracking_file}")
    
    @staticmethod
    def get_last_experiment_dir(base_results_dir: str = None) -> Path:
        """Get the last experiment directory from tracking file.
        
        Args:
            base_results_dir: Base results directory (optional)
            
        Returns:
            Path to the last experiment directory
        """
        if base_results_dir is None:
            base_results_dir = get_data_path("src/data/results")
        else:
            base_results_dir = Path(base_results_dir)
        
        tracking_file = base_results_dir / "last_experiment.txt"
        
        if not tracking_file.exists():
            raise FileNotFoundError(f"No last experiment tracking file found at: {tracking_file}")
        
        with open(tracking_file, 'r') as f:
            last_dir_name = f.read().strip()
        
        return base_results_dir / last_dir_name