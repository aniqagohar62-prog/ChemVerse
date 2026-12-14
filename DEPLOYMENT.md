# ChemVerse free deployment notes

ChemVerse can use Vercel Hobby for both the Next.js frontend and the FastAPI backend. Create two Vercel projects from the same GitHub repository.

## Frontend project
- Repository: aniqagohar62-prog/ChemVerse
- Root Directory: src/frontend
- Framework: Next.js
- Environment variable: NEXT_PUBLIC_API_BASE_URL = the deployed backend project URL, without a trailing slash.

## Backend project
- Repository: aniqagohar62-prog/ChemVerse
- Root Directory: . (repository root)
- The root requirements.txt, .python-version, and pyproject.toml configure the FastAPI deployment.
- The FastAPI entrypoint is src.backend.api.main:app.
- Environment variable: CORS_ORIGINS = the exact frontend production origin, for example https://chemverse.vercel.app.
- Health check: /health; API documentation: /docs.

## Free-tier and storage limitations
- Vercel Hobby is $0 for eligible personal, non-commercial projects. It has usage and function limits; check the current plan terms before commercial use.
- FastAPI runs as a Vercel Function, not as an always-running server. Heavy RDKit calculations and long-running uploads may hit free-tier limits.
- In Vercel, spectroscopy uploads are written under /tmp/chemverse/spectroscopy. This is temporary instance storage, not durable storage; files can disappear after a cold start or instance replacement. Do not use it as the only copy of irreplaceable experimental data.
- A persistent, multi-user spectroscopy library would need an external storage service. No paid storage is required for the initial site deployment, but durable file storage is not included in this setup.

## Local development
The local API continues to use the project data folder and defaults to localhost CORS origins when CORS_ORIGINS is not set.
