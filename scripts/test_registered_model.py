from fraud_detection.utils.mlflow_manager import MLflowManager

mlflow_manager = MLflowManager()

model = mlflow_manager.load_registered_model(version="1")

print("Model loaded successfully!")
print(type(model))