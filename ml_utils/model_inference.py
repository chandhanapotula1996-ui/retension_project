import pandas as pd
import numpy as np
import joblib
import mlflow
from common.decorators import safe_callback
from common.logger import get_logger

logger = get_logger(__name__)

@safe_callback
def inference_code(df, model_name = "CustomerPurchaseModel"):

    try:
        logger.info("Starting model inference.")
        # ---- Step 1. Load saved pipeline ----
        # pipeline = joblib.load(model_path)
        mlflow.set_tracking_uri("file:./ml_models")
        model = mlflow.sklearn.load_model(f"models:/{model_name}/1")
        # df = pd.read_csv(path)
        df.drop(columns = ["purchased"], inplace=True, errors='ignore')
        # ---- Step 3. Predict ----
        predictions = model.predict(df)
        list_pred = []
        # ---- Step 4. Print results ----
        list_pred = ['Yes' if pred == 1 else 'No' for i, pred in enumerate(predictions)]
        logger.info("Model inference completed.")
        return list_pred
    except FileNotFoundError as fnf_error:
        logger.error(f"File not found: {fnf_error}")
        return None
    except Exception as e:
        logger.error(f"Error during model inference: {e}")
        return None