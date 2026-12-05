
from fastapi import FastAPI, HTTPException
from pathlib import Path
import pandas as pd
import joblib

from api.schemas import ChurnInput, BatchChurnInput

# Initialize FastAPI
app = FastAPI(
    title="Netflix Customer Churn Prediction API",
    description="Predict customer churn using a trained ML model",
    version="1.0.0"
)

# Locate and load the saved model
# Locate and load the saved model
PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = PROJECT_ROOT / "models" / "churn_pipeline.pkl"

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")

print("Loaded model from:", MODEL_PATH)

model = joblib.load(MODEL_PATH)

# Health check
@app.get("/")
def home():
    return {"message": "Netflix Churn Prediction API is running"}

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model_loaded": model is not None
    }


# Model information endpoint
@app.get("/model-info")
def model_info():

    feature_columns = [
        "age",
        "gender",
        "subscription_type",
        "watch_hours",
        "last_login_days",
        "region",
        "device",
        "monthly_fee",
        "payment_method",
        "number_of_profiles",
        "avg_watch_time_per_day",
        "favorite_genre",
        "flag_watchtime_gt24",
        "is_bad_watchtime"
    ]

    return {
        "model_name": "Netflix Customer Churn Prediction",
        "model_type": "Scikit-learn Pipeline",
        "model_file": MODEL_PATH.name,
        "model_loaded": model is not None,
        "prediction_threshold": 0.50,
        "total_features": len(feature_columns),
        "features": feature_columns,
        "available_endpoints": [
            "/predict",
            "/predict/batch",
            "/model-info"
        ]
    }


# Customer churn prediction
@app.post("/predict")
def predict_churn(customer: ChurnInput):

    try:
        # Convert request into dictionary
        data = customer.model_dump()

        # Keep customer ID separate from ML features
        customer_id = data.pop("customer_id", None)

        # Maintain the exact training feature order
        feature_columns = [
            "age",
            "gender",
            "subscription_type",
            "watch_hours",
            "last_login_days",
            "region",
            "device",
            "monthly_fee",
            "payment_method",
            "number_of_profiles",
            "avg_watch_time_per_day",
            "favorite_genre",
            "flag_watchtime_gt24",
            "is_bad_watchtime"
        ]

        # Create input DataFrame
        input_data = pd.DataFrame(
            [data],
            columns=feature_columns
        )

        # Generate prediction
        probability = float(
            model.predict_proba(input_data)[0][1]
        )

        prediction = int(probability >= 0.50)

        return {
            "customer_id": customer_id,
            "churn_prediction": "Yes" if prediction == 1 else "No",
            "churn_probability": round(probability, 4),
            "risk_level": "High" if prediction == 1 else "Low"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# Batch customer churn prediction
@app.post("/predict/batch")
def predict_batch(batch: BatchChurnInput):

    try:
        feature_columns = [
            "age",
            "gender",
            "subscription_type",
            "watch_hours",
            "last_login_days",
            "region",
            "device",
            "monthly_fee",
            "payment_method",
            "number_of_profiles",
            "avg_watch_time_per_day",
            "favorite_genre",
            "flag_watchtime_gt24",
            "is_bad_watchtime"
        ]

        # Convert all customers into dictionaries
        customer_data = []
        customer_ids = []

        for customer in batch.customers:
            data = customer.model_dump()

            customer_id = data.pop("customer_id", None)

            customer_ids.append(customer_id)
            customer_data.append(data)

        # Create one DataFrame for all customers
        input_data = pd.DataFrame(
            customer_data,
            columns=feature_columns
        )

        # Generate predictions for the entire batch
        probabilities = model.predict_proba(input_data)[:, 1]

        results = []

        for customer_id, probability in zip(customer_ids, probabilities):

            probability = float(probability)
            prediction = int(probability >= 0.50)

            results.append({
                "customer_id": customer_id,
                "churn_prediction": "Yes" if prediction == 1 else "No",
                "churn_probability": round(probability, 4),
                "risk_level": "High" if prediction == 1 else "Low"
            })

        return {
            "total_customers": len(results),
            "predictions": results
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
