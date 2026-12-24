from fraud_detection.utils.logger import get_logger

#logger
logger = get_logger(__name__)


class ModelSelector:
    def select_best_model(self,experiment_results:list[dict]):
        logger.info("selecting best model...")
        try:
            #filter results where recall>=90%
            eligible_models = [result for result in experiment_results if result["metrics"]["recall"]>=0.85]

            if not eligible_models:
                raise ValueError("No model satisfies the minimum recall constraint.")
            
            #select best model with lowest business cost
            best_model = min(
                eligible_models,
                key = lambda item: (item["metrics"]["business_cost"],-item["metrics"]["avg_precision"])
            )

            logger.info(f"Selected best model: {best_model["experiment_name"]}")
            return best_model
        
        except Exception:
            logger.exception("Failed to find best model")
            raise
