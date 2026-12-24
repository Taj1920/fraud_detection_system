from fraud_detection.models.artifacts import ModelArtifactManager

artifact_manager = ModelArtifactManager()

model = artifact_manager.load_model()
threshold = artifact_manager.load_threshold()

print("Model loaded:", type(model))
print("Threshold:", threshold)