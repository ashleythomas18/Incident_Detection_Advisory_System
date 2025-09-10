import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score
import joblib
import os
from typing import Dict, List, Tuple, Optional
import logging
from config import Config

# Configure logging
logging.basicConfig(level=getattr(logging, Config.LOG_LEVEL))
logger = logging.getLogger(__name__)

class AnomalyDetector:
    """
    Isolation Forest based anomaly detection for EMI payment streams
    """
    
    def __init__(self):
        self.model = None
        self.scaler = MinMaxScaler()
        self.is_trained = False
        self.feature_names = Config.get_feature_names()
        self.scaling_params = Config.get_scaling_params()
        
    def generate_baseline_data(self, n_samples: int = None) -> pd.DataFrame:
        """
        Generate synthetic baseline data for training the model
        """
        if n_samples is None:
            n_samples = Config.BASELINE_SAMPLES
            
        logger.info(f"Generating {n_samples} baseline samples...")
        
        # Generate normal transaction patterns
        np.random.seed(42)
        
        data = {
            'failure_rate': np.random.beta(2, 8, n_samples),  # Low failure rates (0-0.3)
            'avg_latency': np.random.gamma(2, 400, n_samples),  # 200-1200ms typical
            'error_code_entropy': np.random.beta(1, 3, n_samples) * 2,  # Low entropy
            'total_events': np.random.poisson(15, n_samples),  # 10-25 events per window
            'region_entropy': np.random.beta(2, 3, n_samples)  # Moderate region diversity
        }
        
        # Add some anomalies (10% of data)
        anomaly_indices = np.random.choice(n_samples, size=int(n_samples * 0.1), replace=False)
        
        for idx in anomaly_indices:
            # High failure rate anomaly
            if np.random.random() < 0.5:
                data['failure_rate'][idx] = np.random.uniform(0.6, 0.9)
                data['avg_latency'][idx] = np.random.uniform(3000, 8000)
            # High latency anomaly
            else:
                data['avg_latency'][idx] = np.random.uniform(5000, 15000)
                data['error_code_entropy'][idx] = np.random.uniform(2.5, 3.0)
        
        df = pd.DataFrame(data)
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(Config.BASELINE_DATA_PATH), exist_ok=True)
        
        # Save baseline data
        df.to_csv(Config.BASELINE_DATA_PATH, index=False)
        logger.info(f"Baseline data saved to {Config.BASELINE_DATA_PATH}")
        
        return df
    
    def load_baseline_data(self) -> pd.DataFrame:
        """
        Load baseline data from file or generate if not exists
        """
        if os.path.exists(Config.BASELINE_DATA_PATH):
            logger.info(f"Loading baseline data from {Config.BASELINE_DATA_PATH}")
            return pd.read_csv(Config.BASELINE_DATA_PATH)
        else:
            logger.info("Baseline data not found, generating new data...")
            return self.generate_baseline_data()
    
    def preprocess_features(self, data: pd.DataFrame) -> np.ndarray:
        """
        Preprocess features for model input
        """
        # Select only the required features
        features = data[self.feature_names].copy()
        
        # Apply scaling
        scaled_features = self.scaler.fit_transform(features)
        
        return scaled_features
    
    def train_model(self, data: pd.DataFrame = None) -> bool:
        """
        Train the Isolation Forest model
        """
        try:
            if data is None:
                data = self.load_baseline_data()
            
            logger.info("Training Isolation Forest model...")
            
            # Preprocess features
            X = self.preprocess_features(data)
            
            # Initialize and train model
            self.model = IsolationForest(**Config.get_training_config())
            self.model.fit(X)
            
            # Test model on training data
            predictions = self.model.predict(X)
            anomaly_scores = self.model.score_samples(X)
            
            # Convert predictions to binary (1 for normal, -1 for anomaly)
            binary_predictions = (predictions == 1).astype(int)
            
            # Calculate metrics
            accuracy = accuracy_score([1] * len(data), binary_predictions)
            precision = precision_score([1] * len(data), binary_predictions, zero_division=0)
            recall = recall_score([1] * len(data), binary_predictions, zero_division=0)
            
            logger.info(f"Model training completed:")
            logger.info(f"  - Accuracy: {accuracy:.3f}")
            logger.info(f"  - Precision: {precision:.3f}")
            logger.info(f"  - Recall: {recall:.3f}")
            
            self.is_trained = True
            return True
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            return False
    
    def predict_anomaly(self, features: Dict[str, float]) -> Dict[str, any]:
        """
        Predict anomaly score for given features
        """
        if not self.is_trained or self.model is None:
            logger.error("Model not trained. Please train the model first.")
            return {
                "error": "Model not trained",
                "anomaly_score": 0.0,
                "is_anomaly": False
            }
        
        try:
            # Extract features in correct order
            feature_vector = []
            for feature_name in self.feature_names:
                if feature_name in features:
                    feature_vector.append(features[feature_name])
                else:
                    logger.warning(f"Missing feature: {feature_name}, using default value 0")
                    feature_vector.append(0.0)
            
            # Convert to numpy array and reshape
            X = np.array(feature_vector).reshape(1, -1)
            
            # Scale features using fitted scaler
            X_scaled = self.scaler.transform(X)
            
            # Get anomaly score (lower = more anomalous)
            raw_score = self.model.score_samples(X_scaled)[0]
            
            # Convert to 0-1 scale where 1 = most anomalous
            anomaly_score = 1.0 - (raw_score + 0.5)  # Normalize to 0-1
            
            # Determine if anomaly based on threshold
            is_anomaly = anomaly_score > Config.ANOMALY_THRESHOLD
            
            result = {
                "anomaly_score": float(anomaly_score),
                "is_anomaly": bool(is_anomaly),
                "threshold": Config.ANOMALY_THRESHOLD,
                "features_used": self.feature_names,
                "raw_score": float(raw_score)
            }
            
            if Config.ENABLE_MODEL_LOGGING:
                logger.info(f"Anomaly prediction: score={anomaly_score:.3f}, is_anomaly={is_anomaly}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error predicting anomaly: {str(e)}")
            return {
                "error": str(e),
                "anomaly_score": 0.0,
                "is_anomaly": False
            }
    
    def get_model_info(self) -> Dict[str, any]:
        """
        Get information about the trained model
        """
        return {
            "model_type": Config.MODEL_TYPE,
            "is_trained": self.is_trained,
            "feature_names": self.feature_names,
            "anomaly_threshold": Config.ANOMALY_THRESHOLD,
            "contamination": Config.CONTAMINATION,
            "training_config": Config.get_training_config()
        }
    
    def save_model(self, filepath: str = "model/anomaly_detector.pkl") -> bool:
        """
        Save the trained model to disk
        """
        try:
            if not self.is_trained:
                logger.error("Cannot save untrained model")
                return False
            
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            model_data = {
                'model': self.model,
                'scaler': self.scaler,
                'feature_names': self.feature_names,
                'config': {
                    'anomaly_threshold': Config.ANOMALY_THRESHOLD,
                    'contamination': Config.CONTAMINATION
                }
            }
            
            joblib.dump(model_data, filepath)
            logger.info(f"Model saved to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            return False
    
    def load_model(self, filepath: str = "model/anomaly_detector.pkl") -> bool:
        """
        Load a trained model from disk
        """
        try:
            if not os.path.exists(filepath):
                logger.error(f"Model file not found: {filepath}")
                return False
            
            model_data = joblib.load(filepath)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_names = model_data['feature_names']
            
            self.is_trained = True
            logger.info(f"Model loaded from {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return False
