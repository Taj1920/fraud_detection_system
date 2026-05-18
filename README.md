# Fraud Detection System

## Folder Structure

```text
Fraud_detection_system/
│
├── backend/
│   └── app/
│       ├── api/
│       │   └── routes.py
│       │
│       ├── db/
│       │   ├── db.py
│       │   ├── crud.py
│       │   └── init_db.py
│       │
│       ├── kafka/
│       │   ├── config.py
│       │   ├── producer.py
│       │   ├── consumer.py
│       │   └── db_consumer.py
│       │
│       ├── schemas/
│       │   ├── transaction.py
│       │   └── response.py
│       │
│       ├── services/
│       │   ├── __init__.py
│       │   ├── feature_engineering.py
│       │   ├── inference_service.py
│       │   └── rules_engine.py
│       │
│       └── main.py
│
├── frontend/
│   ├── api/
│   │   └── client.py
│   │
│   ├── assets/
│   │
│   ├── pages/
│   │   ├── overview.py
│   │   ├── realtime.py
│   │   ├── analytics.py
│   │   ├── alerts.py
│   │   └── transactions.py
│   │
│   └── app.py
│
├── models/
│   ├── artifacts/
│   │   ├── best_model/
│   │   └── models/
│   │
│   └── training/
│       ├── train.py
│       ├── evaluate.py
│       └── model_pipeline.py
│
├── data/
│   ├── fraudTrain.csv
│   └── fraudTest.csv
│
├── notebooks/
│   ├── eda.ipynb
│   └── experiments.ipynb
│
├── utils/
│   └── logger.py
│
├── logs/
│
├── app.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── LICENSE
```

---

# Folder Descriptions

## backend/

Contains the complete FastAPI backend application.

### app/

Core backend application package.

#### api/

Handles API routing and endpoint definitions.

* `routes.py` → Contains transaction, analytics, prediction, and alert APIs.

#### db/

Database-related operations and setup.

* `db.py` → Database connection/session configuration.
* `crud.py` → Database CRUD operations.
* `init_db.py` → Database initialization and table creation logic.

#### kafka/

Kafka streaming integration layer.

* `config.py` → Kafka configuration settings.
* `producer.py` → Produces transaction events to Kafka topics.
* `consumer.py` → Consumes Kafka transaction streams.
* `db_consumer.py` → Consumes Kafka messages and stores them in the database.

#### schemas/

Pydantic request/response schemas for validation.

* `transaction.py` → Transaction request/response schema definitions.
* `response.py` → Standard API response schemas.

#### services/

Core business logic and ML inference services.

* `feature_engineering.py` → Transaction preprocessing and feature transformation.
* `inference_service.py` → Fraud prediction inference logic.
* `rules_engine.py` → Rule-based fraud detection logic.
* `__init__.py` → Initializes service package.

#### main.py

FastAPI backend application entry point.

---

## frontend/

Streamlit dashboard application.

### app.py

Main Streamlit dashboard launcher.

### api/

Frontend API integration layer.

* `client.py` → Handles communication with backend APIs.

### assets/

Static frontend resources such as images, icons, and styles.

### pages/

Streamlit dashboard pages/modules.

* `overview.py` → Dashboard overview and KPI metrics.
* `realtime.py` → Real-time transaction monitoring page.
* `analytics.py` → Fraud analytics and visualization page.
* `alerts.py` → Fraud alerts monitoring page.
* `transactions.py` → Transaction history and details page.

---

## models/

Machine learning model storage and training pipeline.

### artifacts/

Saved model artifacts and deployment-ready files.

* `best_model/` → Best-performing trained fraud model.
* `models/` → Additional trained models and artifacts.

### training/

Model training and evaluation scripts.

* `train.py` → Model training pipeline.
* `evaluate.py` → Model evaluation logic.
* `model_pipeline.py` → End-to-end ML pipeline workflow.

---

## data/

Dataset storage used for training and testing.

* `fraudTrain.csv` → Training dataset.
* `fraudTest.csv` → Testing dataset.

---

## notebooks/

Jupyter notebooks for experimentation and analysis.

* `eda.ipynb` → Exploratory Data Analysis notebook.
* `experiments.ipynb` → Model experimentation notebook.

---

## utils/

Shared utility/helper modules.

* `logger.py` → Centralized logging utility.

---

## logs/

Stores application runtime logs and diagnostics.

---

# Root-Level Files

* `app.py` → Main project orchestration entry point.
* `Dockerfile` → Docker container configuration for the application.
* `docker-compose.yml` → Multi-container orchestration setup for backend, frontend, Kafka, and database services.
* `requirements.txt` → Python dependencies for the project.
* `README.md` → Project documentation and setup instructions.
* `LICENSE` → Project license information.
