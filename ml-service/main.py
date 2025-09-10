from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional
import uvicorn
import logging
from datetime import datetime

from config import Config
from anomaly_detector import AnomalyDetector

# Configure logging
logging.basicConfig(level=getattr(logging, Config.LOG_LEVEL))
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=Config.API_TITLE,
    description=Config.API_DESCRIPTION,
    version=Config.API_VERSION
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize anomaly detector
anomaly_detector = AnomalyDetector()

# Pydantic models for request/response
class AnomalyRequest(BaseModel):
    failure_rate: float
    avg_latency: float
    error_code_entropy: float
    total_events: int
    region_entropy: float

class AnomalyResponse(BaseModel):
    anomaly_score: float
    is_anomaly: bool
    threshold: float
    features_used: list
    raw_score: float
    timestamp: str
    prediction_time_ms: float

class ModelInfoResponse(BaseModel):
    model_type: str
    is_trained: bool
    feature_names: list
    anomaly_threshold: float
    contamination: float
    training_config: Dict[str, Any]
    last_training: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    service: str
    port: int
    model_status: str
    timestamp: str

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize the model on startup"""
    logger.info("🚀 Starting ML Anomaly Detection Service...")
    
    try:
        # Try to load existing model first
        if not anomaly_detector.load_model():
            logger.info("No existing model found, training new model...")
            # Train the model with baseline data
            success = anomaly_detector.train_model()
            if success:
                logger.info("✅ Model trained successfully")
                # Save the trained model
                anomaly_detector.save_model()
            else:
                logger.error("❌ Failed to train model")
        else:
            logger.info("✅ Model loaded successfully")
            
    except Exception as e:
        logger.error(f"❌ Error during startup: {str(e)}")
        # Fallback: train a new model
        try:
            logger.info("Attempting to train fallback model...")
            anomaly_detector.train_model()
            anomaly_detector.save_model()
        except Exception as fallback_error:
            logger.error(f"❌ Fallback model training failed: {str(fallback_error)}")

# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        service="ML Anomaly Detection Service",
        port=Config.PORT,
        model_status="trained" if anomaly_detector.is_trained else "not_trained",
        timestamp=datetime.now().isoformat()
    )

# Model information endpoint
@app.get("/model/info", response_model=ModelInfoResponse)
async def get_model_info():
    """Get information about the trained model"""
    if not anomaly_detector.is_trained:
        raise HTTPException(status_code=503, detail="Model not trained")
    
    info = anomaly_detector.get_model_info()
    return ModelInfoResponse(**info)

# Anomaly scoring endpoint
@app.post("/score", response_model=AnomalyResponse)
async def score_anomaly(request: AnomalyRequest):
    """
    Score transaction data for anomaly detection
    
    Features:
    - failure_rate: Ratio of failed transactions (0.0 to 1.0)
    - avg_latency: Average response time in milliseconds
    - error_code_entropy: Shannon entropy of error codes
    - total_events: Number of events in the time window
    - region_entropy: Diversity of regions in the window
    """
    import time
    start_time = time.time()
    
    try:
        # Validate input features
        features = {
            "failure_rate": request.failure_rate,
            "avg_latency": request.avg_latency,
            "error_code_entropy": request.error_code_entropy,
            "total_events": request.total_events,
            "region_entropy": request.region_entropy
        }
        
        # Check if model is trained
        if not anomaly_detector.is_trained:
            raise HTTPException(status_code=503, detail="Model not trained. Please wait for training to complete.")
        
        # Get anomaly prediction
        prediction = anomaly_detector.predict_anomaly(features)
        
        if "error" in prediction:
            raise HTTPException(status_code=500, detail=prediction["error"])
        
        # Calculate prediction time
        prediction_time = (time.time() - start_time) * 1000
        
        # Return response
        return AnomalyResponse(
            anomaly_score=prediction["anomaly_score"],
            is_anomaly=prediction["is_anomaly"],
            threshold=prediction["threshold"],
            features_used=prediction["features_used"],
            raw_score=prediction["raw_score"],
            timestamp=datetime.now().isoformat(),
            prediction_time_ms=round(prediction_time, 2)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in anomaly scoring: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# Retrain model endpoint
@app.post("/model/retrain")
async def retrain_model():
    """Retrain the anomaly detection model with fresh baseline data"""
    try:
        logger.info("🔄 Retraining model...")
        
        # Generate new baseline data and retrain
        success = anomaly_detector.train_model()
        
        if success:
            # Save the retrained model
            anomaly_detector.save_model()
            logger.info("✅ Model retrained and saved successfully")
            return {
                "message": "Model retrained successfully",
                "timestamp": datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to retrain model")
            
    except Exception as e:
        logger.error(f"Error retraining model: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retraining model: {str(e)}")

# Test endpoint with sample data
@app.get("/test")
async def test_endpoint():
    """Test endpoint with sample anomaly detection"""
    try:
        # Sample test data
        test_features = {
            "failure_rate": 0.7,  # High failure rate
            "avg_latency": 5000,   # High latency
            "error_code_entropy": 2.8,  # High entropy
            "total_events": 20,
            "region_entropy": 0.8
        }
        
        if not anomaly_detector.is_trained:
            return {"error": "Model not trained yet"}
        
        prediction = anomaly_detector.predict_anomaly(test_features)
        
        return {
            "test_features": test_features,
            "prediction": prediction,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error in test endpoint: {str(e)}")
        return {"error": str(e)}

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with service information"""
    return {
        "service": "ML Anomaly Detection Service",
        "version": Config.API_VERSION,
        "description": "Isolation Forest based anomaly detection for EMI payment streams",
        "endpoints": {
            "health": "/health",
            "score": "/score",
            "model_info": "/model/info",
            "retrain": "/model/retrain",
            "test": "/test"
        },
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    logger.info(f"🤖 Starting ML Service on {Config.HOST}:{Config.PORT}")
    uvicorn.run(
        "main:app",
        host=Config.HOST,
        port=Config.PORT,
        reload=Config.DEBUG,
        log_level=Config.LOG_LEVEL.lower()
    )
