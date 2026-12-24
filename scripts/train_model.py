from fraud_detection.pipelines.training_pipeline import TrainingPipeline
from fraud_detection.utils.logger import get_logger

#logger 
logger = get_logger(__name__)

#model training entry point script
def main():
    pipeline = TrainingPipeline()
    best_model = pipeline.run_pipeline()
    print(best_model)


if __name__ == "__main__":
    main()