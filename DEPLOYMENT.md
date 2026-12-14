# ChemVerse deployment notes

## Frontend (Vercel)
- Import this repository into Vercel.
- Set the project Root Directory to `src/frontend`.
- Framework preset: Next.js.
- Add environment variable `NEXT_PUBLIC_API_BASE_URL` with the deployed Render API URL (for example, `https://chemverse-api.onrender.com`, without a trailing slash).
- Deploy.

## Backend (Render)
- Create a Web Service from this repository, or use the root `render.yaml` Blueprint.
- The service runs from the repository root and installs `requirements-backend.txt`.
- Set `CORS_ORIGINS` to the exact Vercel production origin, e.g. `https://your-project.vercel.app` (comma-separate any additional trusted origins).
- Health check: `/health`.

## Free-tier limitations
- Render free web services spin down after 15 minutes without inbound traffic and may take about a minute to wake.
- The free service filesystem is ephemeral. Spectroscopy uploads saved under `data/input/spectroscopy` can be lost when the service sleeps, restarts, or redeploys. Do not use the free deployment as durable storage for irreplaceable experimental data.
- Render free instances have limited memory/CPU. Large RDKit, Excel, or spectroscopy jobs may exceed free resources.
- Vercel Hobby is intended for personal, non-commercial use. Check the current plan terms before using ChemVerse commercially.

## Local development
The local API continues to default to localhost origins when `CORS_ORIGINS` is not set.
