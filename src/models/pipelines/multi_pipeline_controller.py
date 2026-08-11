import pandas as pd

from src.config.paths import get_data_path
from src.models.pipelines.k_nearest_neighbor.KNNRegressorPipeline import KNNRegressorPipeline
from src.models.pipelines.random_forest.RandomForestRegressorPipeline import RandomForestRegressorPipeline
from src.models.pipelines.signal_server.SignalServerLookupPipeline import SignalServerLookupPipeline
from src.models.pipelines.traditional.TraditionalPropagationPipeline import TraditionalPropagationPipeline


def run_multi_pipeline_experiment(train_df: pd.DataFrame, test_df: pd.DataFrame, random_seed: int, sample_number: int,
                                   return_predictions: bool = False):
    """Run multi-pipeline experiment with given file path and sample size.
    
    Args:
        train_df: Training dataframe
        test_df: Test dataframe
        file_path: Path to the CSV file containing LoRa data
        sample_number: Number of samples to use from the dataframe
        experiment_id: MLflow experiment ID (unused when enable_mlflow=False)
        create_parent_run: Whether to create a parent MLflow run (unused when enable_mlflow=False)
        enable_mlflow: Whether to enable MLflow logging (default: False)
        return_predictions: Whether to return predictions and residuals (default: False)
        
    Returns:
        Dict containing comprehensive metrics (RMSE, R², MedianAE) for each model type and configuration.
        If return_predictions=True, also includes predictions and residuals.
    """

    # Data sampling
    required_columns = [
        "latitude_x",
        "longitude_x",
        "latitude_y",
        "longitude_y",
        "path_loss",
        "hash",
        "distance_to_gateway",
        "antenna_height",
        "Ground Elevation Tx with Antenna height",
        "Ground Elevation Rx with Antenna height",
        "Rx Antenna height to clear the first Fresnel zone",
        "Rx Antenna height to clear all obstructions detected",
        "Rx Antenna height to clear 60% of the first Fresnel zone",
        "FSPL",
        "Downtilt angle to Tx",
        "Downtilt angle to Rx",
        "Azimuth to Tx",
        "Azimuth to Rx",
        "Distance to Rx"
    ]

    filtered_train_df = train_df[required_columns]
    filtered_test_df = test_df[required_columns]

    print(f"Training set size: {len(train_df)}")
    print(f"Test set size: {len(test_df)}")

    print("Data processing complete")

    # Common configuration
    label = "path_loss"
    features = [
        "latitude_x",
        "longitude_x",
        "latitude_y",
        "longitude_y",
    ]

    features_rf = [
        "Ground Elevation Tx with Antenna height",
        "Ground Elevation Rx with Antenna height",
        "Rx Antenna height to clear the first Fresnel zone",
        "Rx Antenna height to clear all obstructions detected",
        "Rx Antenna height to clear 60% of the first Fresnel zone",
        "FSPL",
        "Downtilt angle to Tx",
        "Downtilt angle to Rx",
        "Azimuth to Tx",
        "Azimuth to Rx",
        "Distance to Rx"
    ]

    # Pre-compute data splits to avoid repeated operations
    X_train = filtered_train_df.drop(columns=[label])
    y_train = filtered_train_df[label]
    X_test = filtered_test_df.drop(columns=[label])
    y_test = filtered_test_df[label]

    # Pipeline-specific configurations
    knn_config = {
        "n_neighbors": [3, 7, 31],
        "weights": ["distance", "uniform"],
        "algorithm": "kd_tree",
    }

    # RandomForest: no hyperparameter grid search
    rf_config = {}

    lookup_config = {
        "lookup_file_path": get_data_path("src/data/preparation/signalserver_hash.csv"),
        "hash_column": "hash",
        "models": ["ecc33", "cost_hata", "ericcson", "egli", "itm", "itwom"],
    }

    classic_config = {
        "models": [
            "ldpl_dortmund",
            "ldpl_bonn",
            "ldpl_oulu",
            "ldpl_ghent",
            "beirut",
            "okumura_hata",
            "winnerplus",
        ],
        "lora_freq": 868,
        "eirp_and_rx_gain_loss": 15,
        "sensor_height": 3.5,
    }

    print("Created Pipeline Configurations")

    # Main experiment function
    def run_experiment():
        print("Started experiment run")

        # Run KNN experiments
        print("Running KNN Pipeline Experiments...")

        knn_pipeline = KNNRegressorPipeline(
            X_train=X_train,
            y_train=y_train,
            X_test=X_test,
            y_test=y_test,
            features=features,
            n_neighbors=knn_config["n_neighbors"],
            weights=knn_config["weights"],
            algorithm=knn_config["algorithm"]
        )
        knn_metrics = knn_pipeline.run_full_pipeline()

        # Run Random Forest experiments
        print("Running Random Forest Pipeline Experiments...")

        rf_pipeline = RandomForestRegressorPipeline(
            X_train=X_train,
            y_train=y_train,
            X_test=X_test,
            y_test=y_test,
            features=features_rf,
            label=label,
            random_state=random_seed,
        )
        rf_metrics = rf_pipeline.run_full_pipeline()

        # Run Lookup experiments
        print("Running Lookup Pipeline Experiments...")

        lookup_pipeline = SignalServerLookupPipeline(
            X_test=X_test,
            y_test=y_test,
            lookup_file_path=lookup_config["lookup_file_path"],
            hash_column=lookup_config["hash_column"],
            models=lookup_config["models"],
        )
        lookup_metrics = lookup_pipeline.run_full_pipeline()

        # Run Classic Propagation experiments
        print("Running Classic Propagation Pipeline Experiments...")

        classic_pipeline = TraditionalPropagationPipeline(
            X_test=X_test,
            y_test=y_test,
            models=classic_config["models"],
            lora_freq=classic_config["lora_freq"],
            eirp_and_rx_gain_loss=classic_config["eirp_and_rx_gain_loss"],
            sensor_height=classic_config["sensor_height"],
        )
        classic_metrics = classic_pipeline.run_full_pipeline()

        if return_predictions:
            # Collect predictions and residuals from all pipelines
            knn_predictions = {}
            rf_predictions = {}
            lookup_predictions = {}
            classic_predictions = {}

            # KNN predictions and residuals
            for model_key, predictions in knn_pipeline.preds.items():
                residuals = y_test.values - predictions
                knn_predictions[model_key] = {
                    'predictions': predictions,
                    'residuals': residuals,
                    'y_true': y_test.values
                }

            # RF predictions and residuals  
            for model_key, predictions in rf_pipeline.preds.items():
                residuals = y_test.values - predictions
                rf_predictions[model_key] = {
                    'predictions': predictions,
                    'residuals': residuals,
                    'y_true': y_test.values
                }

            # Lookup predictions and residuals
            for model_key, predictions in lookup_pipeline.predictions.items():
                residuals = y_test.values - predictions
                lookup_predictions[model_key] = {
                    'predictions': predictions,
                    'residuals': residuals,
                    'y_true': y_test.values
                }

            # Classic predictions and residuals
            for model_key, predictions in classic_pipeline.predictions.items():
                residuals = y_test.values - predictions
                classic_predictions[model_key] = {
                    'predictions': predictions,
                    'residuals': residuals,
                    'y_true': y_test.values
                }

            return (knn_metrics, rf_metrics, lookup_metrics, classic_metrics,
                    knn_predictions, rf_predictions, lookup_predictions, classic_predictions)

        return knn_metrics, rf_metrics, lookup_metrics, classic_metrics

    # Run the experiment
    experiment_results = run_experiment()

    if return_predictions:
        (knn_metrics, rf_metrics, lookup_metrics, classic_metrics,
         knn_predictions, rf_predictions, lookup_predictions, classic_predictions) = experiment_results

        print("Multi-pipeline experiment completed!")

        # Collect and return all results including predictions
        all_results = {
            'sample_size': sample_number,
            'knn': knn_metrics,
            'random_forest': rf_metrics,
            'lookup': lookup_metrics,
            'classic': classic_metrics,
            'predictions': {
                'knn': knn_predictions,
                'random_forest': rf_predictions,
                'lookup': lookup_predictions,
                'classic': classic_predictions
            }
        }
    else:
        knn_metrics, rf_metrics, lookup_metrics, classic_metrics = experiment_results

        print("Multi-pipeline experiment completed!")

        # Collect and return all metrics results
        all_results = {
            'sample_size': sample_number,
            'knn': knn_metrics,
            'random_forest': rf_metrics,
            'lookup': lookup_metrics,
            'classic': classic_metrics
        }

    return all_results
