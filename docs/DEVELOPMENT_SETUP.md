# ChemVerse Development Setup

## Existing environment

The project currently reuses the existing Conda environment:

- Environment: research
- Python: 3.11.15
- FastAPI: 0.166.0
- Pydantic: 2.14.4
- Uvicorn: 0.55.0
- RDKit: 2026.3.2
- pytest: 9.2.0
- httpx: 0.28.1

No Jupyter extensions were installed or changed. The existing Jupyter/IPython setup remains as it was.

## Start the backend

Open a PowerShell terminal:

    conda activate research
    cd C:\Desktop\ChemVerse
    python -m uvicorn src.backend.api.main:app --reload --host 127.0.0.1 --port 8000

Backend endpoints:

- Health: http://127.0.0.1:8000/health
- OpenAPI documentation: http://127.0.0.1:8000/docs
- Molecular-weight endpoint: POST /api/v1/calculators/molecular-weight

## Start the frontend

Open a second PowerShell terminal:

    cd C:\Desktop\ChemVerse\src\frontend
    npm.cmd run dev -- --hostname 127.0.0.1

Open http://127.0.0.1:3000 in a browser.

The frontend uses NEXT_PUBLIC_API_BASE_URL when supplied and otherwise calls http://127.0.0.1:8000. A sample environment file is provided as .env.local.example; copy it to .env.local only if you need to override the default.

## Tests and quality checks

From C:\Desktop\ChemVerse:

    conda activate research
    python -m pytest -q

From C:\Desktop\ChemVerse\src\frontend:

    npm.cmd run lint
    npx.cmd tsc --noEmit
    npm.cmd run build

## Dependency installation

Backend dependencies are recorded in requirements-backend.txt; test dependencies are in requirements-dev.txt. Install them only into the existing research environment when needed:

    python -m pip install -r requirements-dev.txt

Frontend dependencies and their lockfile are maintained in src\frontend\package.json and src\frontend\package-lock.json:

    npm.cmd ci

The FastAPI CORS allow-list currently permits only localhost development origins on port 3000. Configure an explicit production origin list before deployment. Do not expose the development server publicly.
