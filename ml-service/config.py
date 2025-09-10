import os
from typing import Dict, Any

class Config:
    # Server Configuration
    HOST = "0.0.0.0"
    PORT = 8000
    DEBUG = True
    
    # Model Configuration
    MODEL_TYPE = "isolation_forest"
    ANOMALY_THRESHOLD = 0.7
    CONTAMINATION = 0.1  # Expected proportion of anomalies
    
    # Feature Configuration
    FEATURES = [
        "failure_rate",
        "avg_latency", 
        "error_code_entropy",
        "total_events",
        "region_entropy"
    ]
    
    # Feature Scaling
    FEATURE_SCALING = {
        "failure_rate": {"min": 0.0, "max": 1.0},
        "avg_latency": {"min": 100, "max": 10000},
        "error_code_entropy": {"min": 0.0, "max": 3.0},
        "total_events": {"min": 1, "max": 100},
        "region_entropy": {"min": 0.0, "max": 1.0}
    }
    
    # Baseline Data Configuration
    BASELINE_DATA_PATH = "data/baseline_transactions.csv"
    BASELINE_SAMPLES = 1000
    
    # Model Training Configuration
    TRAINING_CONFIG = {
        "n_estimators": 100,
        "max_samples": "auto",
        "contamination": CONTAMINATION,
        "random_state": 42
    }
    
    # Logging Configuration
    LOG_LEVEL = "INFO"
    ENABLE_MODEL_LOGGING = True
    
    # API Configuration
    API_TITLE = "ML Anomaly Detection Service"
    API_DESCRIPTION = "Isolation Forest based anomaly detection for EMI payment streams"
    API_VERSION = "1.0.0"
    
    @classmethod
    def get_feature_names(cls) -> list:
        """Get list of feature names"""
        return cls.FEATURES.copy()
    
    @classmethod
    def get_scaling_params(cls) -> Dict[str, Dict[str, float]]:
        """Get feature scaling parameters"""
        return cls.FEATURE_SCALING.copy()
    
    @classmethod
    def get_training_config(cls) -> Dict[str, Any]:
        """Get model training configuration"""
        return cls.TRAINING_CONFIG.copy()
