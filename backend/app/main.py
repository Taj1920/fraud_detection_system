from fastapi import FastAPI
from backend.app.api.routes import router,lifespan
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
              title="fraud_detection_system",
              version="0.0.1",
              description="Real time Fraud detection pipeline",
              debug=True,
              lifespan=lifespan
              )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)