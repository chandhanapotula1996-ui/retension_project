# train_model_with_preprocessing.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score
import joblib
import mlflow
import mlflow.sklearn


def model_training(path = "data/train_customer_data.csv"):

    # ---- Step 1. Create sample dataset ----
    try:
        df = pd.read_csv(path)
        print(df.head())

        # Step 2. Split data
        # --------------------------------
        X = df[['age', 'income', 'gender']]
        y = df['purchased']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # --------------------------------
        # Step 3. Define preprocessing
        # --------------------------------
        numeric_features = ['age', 'income']
        categorical_features = ['gender']

        numeric_transformer = StandardScaler()
        categorical_transformer = OneHotEncoder(handle_unknown='ignore')

        preprocessor = ColumnTransformer(
            transformers=[
                ('num', numeric_transformer, numeric_features),
                ('cat', categorical_transformer, categorical_features)
            ]
        )

        # --------------------------------
        # Step 4. Create pipeline
        # --------------------------------
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        pipeline = Pipeline([
            ('preprocessor', preprocessor),
            ('model', model)
        ])

        # --------------------------------
        # Step 5. Start MLflow tracking
        # --------------------------------

        # Change MLflow tracking directory
            

        mlflow.set_experiment("customer_purchase_prediction")

        with mlflow.start_run(run_name="RandomForest_with_Preprocessing"):

            # Train model
            pipeline.fit(X_train, y_train)

            # Evaluate
            y_pred = pipeline.predict(X_test)
            acc = accuracy_score(y_test, y_pred)

            # Log metrics and parameters
            mlflow.log_param("n_estimators", 100)
            mlflow.log_param("test_size", 0.2)
            mlflow.log_metric("accuracy", acc)

            # Log the model to MLflow
            mlflow.sklearn.log_model(
                sk_model=pipeline,
                artifact_path="model",
                registered_model_name="CustomerPurchaseModel"
            )

            print(f"✅ Model trained and logged to MLflow. Accuracy: {acc:.3f}")

        # Optional: Save local backup too
        joblib.dump(pipeline, "ml_model/model_with_preprocessing.pkl")
        print("💾 Local model saved as model_with_preprocessing.pkl")
    except FileNotFoundError as fnf_error:
        print(f"File not found: {fnf_error}")
    except Exception as e:
        print(f"Error during model training: {e}")

if __name__ == "__main__":
    model_training(path = "data/train_customer_data.csv")