"""ChemVerse FastAPI application entry point."""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes.calculators import router as calculators_router
from .routes.spectroscopy import router as spectroscopy_router
from .routes.molecular import router as molecular_router
from .routes.computational import router as computational_router

app = FastAPI(
    title="ChemVerse API",
    description="Scientific chemistry calculators and research tools.",
    version="0.1.0",
)

# Configure exact deployed frontend origins with CORS_ORIGINS (comma-separated).
# Local development origins remain the default for the desktop workflow.
cors_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)

app.include_router(calculators_router, prefix="/api/v1")
app.include_router(spectroscopy_router, prefix="/api/v1")
app.include_router(molecular_router, prefix="/api/v1")
app.include_router(computational_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Simple liveness endpoint; does not run a chemistry calculation."""
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def root() -> dict[str, str]:
    return {"name": "ChemVerse API", "docs": "/docs"}
