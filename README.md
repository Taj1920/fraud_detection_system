# Fraud Detection MLOps Platform

An end-to-end fraud detection platform that trains and evaluates machine-learning models, tracks experiments in MLflow, serves predictions through FastAPI, streams transactions with Apache Kafka, and persists prediction results in MySQL. The application and supporting infrastructure are orchestrated with Docker Compose.

> **Project status:** The Dockerized training workflow, MLflow experiment tracking/model registration, champion-model inference, Kafka transaction-to-prediction flow, and MySQL persistence have been exercised locally. Drift monitoring and automated retraining are planned extensions, not yet part of the implemented workflow.

## Architecture

### High-level workflow

```text
                         MODEL DEVELOPMENT
  FraudTrain.csv / FraudTest.csv
              |
              v
     Data ingestion & validation
              |
              v
       Feature engineering
              |
              v
   Temporal train/validation split
              |
              v
       XGBoost experiments
              |
              v
  Threshold optimization & evaluation
              |
              v
             MLflow
   (tracking, artifacts, registry)
              |
              v
    Final test-set evaluation
              |
              v
       Champion model alias
              |
              +------------------------------+
                                             |
                                             v
                                      FastAPI inference
                                             ^
                                             |
TRANSACTION STREAM                           |
                                             |
Producer --> Kafka: transactions --> Prediction consumer
                                             |
                                             v
                                      FastAPI /predict
                                             |
                                             v
                               Kafka: prediction_results
                                             |
                                             v
                                      DB consumer
                                             |
                                             v
                                           MySQL
```

### Main components

| Component | Responsibility |
|---|---|
| Python training pipeline | Ingestion, validation, feature engineering, temporal split, model experiments, threshold optimization and final evaluation |
| XGBoost / scikit-learn | Fraud classification pipeline with numerical and categorical preprocessing |
| MLflow | Experiment tracking, parameters, metrics, model artifacts, model registration and champion alias |
| FastAPI | Serves predictions using the champion model and its stored threshold |
| Apache Kafka | Decouples transaction production, inference consumption and prediction persistence |
| MySQL | Stores prediction results consumed from Kafka |
| Docker Compose | Runs the application services and infrastructure |
| DVC | Tracks data/model pipeline dependencies and configured remote data/artifact storage |

## Technology stack

- Python 3.12
- uv for dependency and environment management
- pandas, NumPy, scikit-learn, imbalanced-learn and XGBoost
- MLflow
- FastAPI and Uvicorn
- Apache Kafka
- MySQL 8.4
- Docker and Docker Compose
- DVC with a Google Drive remote
- pytest (tests)

## Repository structure

The repository is organized around the `src` Python package and script entry points. The following shows the main project areas; generated files, local environment files, and data contents may not be committed.

```text
Fraud_detection_system/
├── data/
│   ├── raw/
│   │   ├── FraudTrain.csv
│   │   └── FraudTest.csv
│   └── processed/
├── models/
│   └── artifacts/                 # DVC pipeline outputs, where generated
├── backend/
│   └── app/
│       ├── api/
│       │   └── routes.py          # FastAPI routes
│       ├── db/
│       │   ├── db.py              # MySQL connection
│       │   ├── crud.py            # Database operations
│       │   └── init_db.py         # Database initialization
│       ├── kafka/
│       │   ├── producer.py        # Publishes transaction events
│       │   ├── consumer.py        # Consumes transactions / calls inference
│       │   └── db_consumer.py     # Persists prediction events
│       ├── schemas/
│       │   ├── transaction.py     # Transaction request schema
│       │   └── response.py        # API response schema
│       └── main.py                # FastAPI application entry point
├── scripts/
│   └── train_model.py             # Training entry point
├── src/
│   └── fraud_detection/
│       ├── configs/                # Model experiment configurations
│       ├── data/
│       │   ├── ingestion.py
│       │   └── validation.py
│       ├── features/
│       │   └── build_features.py
│       ├── models/
│       │   ├── train.py
│       │   ├── evaluate.py
│       │   ├── predict.py
│       │   ├── threshold_optimizer.py
│       │   ├── model_selector.py
│       │   └── artifacts.py
│       ├── pipelines/
│       │   ├── training_pipeline.py
│       │   ├── evaluation_pipeline.py
│       │   └── inference_pipeline.py
│       └── utils/
│           ├── settings.py
│           ├── logger.py
│           └── mlflow_manager.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── performance/
├── reports/
├── .dvc/
├── dvc.yaml
├── dvc.lock
├── pyproject.toml
├── uv.lock
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## How model training works

The training entry point is `scripts/train_model.py`, which invokes the `TrainingPipeline`.

The pipeline performs the following operations:

1. Loads `data/raw/FraudTrain.csv`.
2. Validates the input dataset.
3. Engineers transaction features, including age, transaction time components and geographical distance.
4. Splits training and validation data temporally using **2020-01-01** as the cutoff.
5. Builds an XGBoost classification pipeline with numerical passthrough and categorical one-hot encoding.
6. Runs the configured model experiments and logs parameters, metrics and model artifacts to MLflow.
7. Optimizes the classification threshold subject to a minimum-recall constraint and configured false-positive/false-negative business costs.
8. Selects and registers the best candidate model.
9. Evaluates the registered candidate on `data/raw/FraudTest.csv`.
10. Promotes the model to the MLflow `champion` alias only when the final evaluation passes the configured recall gate.

The inference pipeline loads the champion model and its threshold from MLflow. The threshold is not intended to be independently hardcoded in the API.

## Prerequisites

Install the following before running the project:

- Git
- Python 3.12
- [uv](https://docs.astral.sh/uv/)
- Docker Desktop with Docker Compose
- DVC (available through the project dependency group)
- Access to the configured DVC Google Drive remote, if datasets must be pulled

On Windows, run the commands below from PowerShell in the project root.

## Project setup

### 1. Clone the repository

```powershell
git clone https://github.com/Taj1920/fraud_detection_system.git
cd fraud_detection_system
```

### 2. Install dependencies

```powershell
uv sync
```

This creates/updates the project virtual environment using `pyproject.toml` and `uv.lock`.

### 3. Configure environment variables

Create a local `.env` file in the project root. Do not commit credentials.

The settings module uses the following application settings (the Docker Compose file may define additional service-specific variables):

```dotenv
# Kafka
KAFKA_BOOTSTRAP_SERVERS=localhost:9092
TOPIC_NAME=transactions
OUTPUT_TOPIC=prediction_results
GROUP_ID=fraud_group
STREAM_DELAY=0.5

# MySQL - use the host and credentials appropriate for your environment
DB_HOST=localhost
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=your_database
DB_PORT=3306

# MLflow
MLFLOW_EXPERIMENT_NAME=fraud_detection_system_docker
MLFLOW_MODEL_NAME=fraud_detection_model
MLFLOW_TRACKING_URI=http://localhost:5000
```

When services run inside Docker Compose, use the Compose service DNS names (for example, `kafka`, `mysql`, and `mlflow`) rather than `localhost` for service-to-service connections. Use the exact variable names and required values in your local Compose configuration.

### 4. Retrieve DVC-managed data

The repository configures a DVC remote named `gdrive_remote`. If the datasets are stored in that remote, authenticate/configure DVC access and pull the tracked data:

```powershell
uv run dvc remote list
uv run dvc status
uv run dvc pull
```

Verify that the expected files are present:

```text
data/raw/FraudTrain.csv
data/raw/FraudTest.csv
```

If you add or update a dataset tracked by DVC, use:

```powershell
uv run dvc add data/raw/FraudTrain.csv
uv run dvc add data/raw/FraudTest.csv
git add data/raw/*.dvc .gitignore
git commit -m "Track fraud datasets with DVC"
git push
uv run dvc push
```

Only run `dvc add` for files you intend to newly track or re-track. If the files are already tracked, use the normal DVC workflow instead of adding them again.

### Common DVC commands

| Command | Purpose |
|---|---|
| `uv run dvc status` | Check whether data or pipeline dependencies changed |
| `uv run dvc pull` | Download tracked data/artifacts from the remote |
| `uv run dvc push` | Upload tracked data/artifacts to the remote |
| `uv run dvc repro` | Reproduce the stages defined in `dvc.yaml` |
| `uv run dvc dag` | Display the pipeline dependency graph |
| `uv run dvc metrics show` | Display tracked metrics |
| `uv run dvc diff` | Compare DVC-tracked outputs between revisions |
| `uv run dvc remote list` | List configured DVC remotes |

The current `dvc.yaml` defines a `train_model` stage with dataset/code dependencies and model artifact/metrics outputs. The manual Docker training command documented below runs the training script directly; it is separate from invoking the DVC pipeline with `dvc repro`.

## Run locally (without Docker)

After installing dependencies, configuring `.env`, retrieving the datasets and starting any required external services (MLflow, Kafka and MySQL), run:

```powershell
uv run python scripts/train_model.py
```

This executes the training pipeline. MLflow must be reachable at the configured tracking URI.

## Run with Docker Compose

Docker Compose is the recommended way to run the complete local service stack.

### 1. Build the application image

```powershell
docker compose build
```

### 2. Start core infrastructure and application services

```powershell
docker compose up -d
```

The project Compose configuration includes the following services:

| Service | Purpose | Typical local endpoint |
|---|---|---|
| `mysql` | Prediction database | Port configured in Compose |
| `kafka` | Kafka broker | Port configured in Compose |
| `mlflow` | MLflow tracking server | `http://localhost:5000` |
| `fastapi` | Prediction API | `http://localhost:8000` |
| `prediction-consumer` | Consumes transaction events and requests predictions | Internal Compose service |
| `db-consumer` | Persists prediction events to MySQL | Internal Compose service |

Check service status and health:

```powershell
docker compose ps
docker compose ps -a
```

### 3. Open the application interfaces

- FastAPI Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- FastAPI health endpoint: [http://localhost:8000/health](http://localhost:8000/health)
- MLflow UI: [http://localhost:5000](http://localhost:5000)

The prediction endpoint is `POST /predict`. Use the request schema displayed by Swagger UI for the current API version.

### 4. Run manual model training

Training is a one-off Compose service under the `training` profile. Start MLflow first:

```powershell
docker compose up -d mlflow
docker compose ps
```

Once MLflow is healthy, execute:

```powershell
docker compose --profile training run --rm trainer
```

The trainer uses the application image, connects to MLflow over the internal Compose network, and needs the local dataset mounted into the container. The Compose trainer service is configured with a read-only data mount (`./data:/app/data:ro`).

### 5. Run the streaming workflow

The transaction streaming workflow is:

```text
producer.py
   |
   v
Kafka topic: transactions
   |
   v
prediction-consumer
   |
   v
FastAPI: /predict (champion model from MLflow)
   |
   v
Kafka topic: prediction_results
   |
   v
db-consumer
   |
   v
MySQL
```

The producer is a finite batch job that reads the test transaction CSV and publishes records to Kafka. The producer Compose service is under the `producer` profile and mounts the local data directory read-only.

Start the producer:

```powershell
docker compose --profile producer up -d --build producer
```

Start the prediction consumer:

```powershell
docker compose up -d prediction-consumer
```

Start the database consumer:

```powershell
docker compose up -d db-consumer
```

Consumers can be started before the producer if you want them waiting for incoming messages. The commands above reflect the project's manual producer-then-consumer execution sequence.

### Useful Docker Compose commands

```powershell
# Build all services
docker compose build

# Build a specific service
docker compose build producer
docker compose build db-consumer

# Start core services
docker compose up -d

# Start MLflow
docker compose up -d mlflow

# Start producer profile
docker compose --profile producer up -d producer

# Run the one-off training job
docker compose --profile training run --rm trainer

# View running and stopped containers
docker compose ps -a

# Follow logs for all services
docker compose logs -f

# Follow logs for a specific service
docker compose logs -f mlflow
docker compose logs -f fastapi
docker compose logs -f producer
docker compose logs -f prediction-consumer
docker compose logs -f db-consumer

# Restart a service
docker compose restart fastapi

# Stop all services without deleting volumes
docker compose stop

# Stop a specific service
docker compose stop producer

# Stop and remove containers/network (named volumes are retained)
docker compose down
```

> **Data safety:** Avoid `docker compose down -v` unless you intentionally want to delete named volumes. This project uses persistent volumes for MySQL, Kafka and MLflow data.

## API usage

The FastAPI application exposes its interactive API documentation at `/docs`. Use Swagger to inspect the current request and response schema and test the prediction endpoint.

- Health check: `GET /health`
- Fraud prediction: `POST /predict`

The inference pipeline:
1. Loads the MLflow champion model and its optimized threshold.
2. Removes an incoming `is_fraud` field if one is supplied.
3. Applies the same feature engineering and feature ordering used for training.
4. Returns the prediction and fraud probability.

Do not send database credentials or other secrets in API requests.

## MLflow

MLflow is used for:

- Experiment and run tracking
- Model hyperparameter logging
- Evaluation metric logging
- Model artifact logging
- Model registration
- Champion alias management

Open the MLflow UI at [http://localhost:5000](http://localhost:5000) when the tracking server is running.

The inference service resolves the model using the registered model's `champion` alias and loads the corresponding threshold from MLflow. After promoting a new champion, restart or refresh the inference service if it only loads the model at application startup.

## Testing

Run the test suite with:

```powershell
uv run pytest
```

Run a specific test directory:

```powershell
uv run pytest tests/unit
uv run pytest tests/integration
uv run pytest tests/performance
```

## Troubleshooting

### MLflow is not reachable

- Check `docker compose ps` and confirm the MLflow service is healthy.
- Check logs with `docker compose logs -f mlflow`.
- Inside Docker, use `http://mlflow:5000` for service-to-service tracking URI; from the host, use `http://localhost:5000`.

### Dataset file not found in a container

- Confirm the files exist under `data/raw/`.
- Confirm the relevant Compose service mounts `./data:/app/data:ro`.
- Recreate/rebuild the affected service after changing its image or Compose configuration.

### Kafka consumers are not receiving messages

- Confirm Kafka is healthy: `docker compose ps`.
- Check producer and consumer logs.
- Confirm the producer publishes to `transactions` and the prediction consumer publishes to `prediction_results`.
- Confirm topic names and bootstrap server settings match across services.

### MySQL connection errors

- Confirm the MySQL service is healthy.
- Verify database name, username, password and host settings.
- Use the Compose service name as the database host from other containers.
- Ensure the application unwraps secret values from settings before passing them to the MySQL connector.

### Rebuild after code or dependency changes

```powershell
docker compose build
docker compose up -d
```

For a single changed service, build and recreate only that service where appropriate.

## Current roadmap

- [x] Dockerized model training service
- [x] MLflow experiment tracking and model registration
- [x] Final evaluation and champion model promotion gate
- [x] FastAPI inference using champion model and threshold
- [x] Kafka transaction and prediction streaming
- [x] MySQL prediction persistence
- [ ] Data drift monitoring and reporting
- [ ] Scheduled drift checks and alerting
- [ ] Policy-based automated retraining
- [ ] Safe inference model refresh after champion promotion
- [ ] CI/CD and production monitoring

## Notes

- Keep `.env`, credentials, local datasets (unless intentionally versioned through DVC), generated model files and runtime state out of Git.
- Use DVC for large data/artifact versioning and Git for source code and pipeline definitions.
- Review model quality and business metrics before promoting any newly trained model.
