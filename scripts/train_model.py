from fraud_detection.pipelines.training_pipeline import TrainingPipeline
from fraud_detection.utils.logger import get_logger

#logger 
logger = get_logger(__name__)

#model training entry point script
def main():
    pipeline = TrainingPipeline()
    model, metrics = pipeline.run_pipeline()
    logger.info(f"Evaluation metrics: {metrics}")


if __name__ == "__main__":
    main()