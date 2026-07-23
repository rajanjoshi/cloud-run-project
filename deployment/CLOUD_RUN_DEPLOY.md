# Cloud Run deployment guide for the Financial Advisor agent

This repository is now configured to expose the ADK agent through the `adk web` command on Cloud Run.

## Files involved

- `Dockerfile` – container image that runs `adk web`
- `requirements.txt` – runtime dependencies for the container
- `cloud_run_service.py` – keeps the `RunRequest` model for future HTTP integration work

## Environment variables

Set the following variables before build or deploy:

```bash
export GOOGLE_CLOUD_PROJECT=<your-project-id>
export GOOGLE_CLOUD_LOCATION=<your-region>
export GOOGLE_GENAI_USE_VERTEXAI=true
```

If you use a service account on Cloud Run, attach a role that can access Vertex AI and any other Google services used by the agent.

## Build the container locally

```bash
docker build -t financial-advisor-cloudrun .
docker run --rm -p 8080:8080 \
  -e GOOGLE_CLOUD_PROJECT=<your-project-id> \
  -e GOOGLE_CLOUD_LOCATION=<your-region> \
  -e GOOGLE_GENAI_USE_VERTEXAI=true \
  financial-advisor-cloudrun
```

## Deploy to Cloud Run

```bash
PROJECT_ID=project-fec0c39a-f0ab-432a-834
REGION=us-central1
SERVICE_NAME=financial-advisor:1.0.1

# Optional: enable the required APIs
# gcloud services enable run.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com

# Build and push container image to Artifact Registry
gcloud artifacts repositories create financial-advisor-repo \
  --repository-format=docker \
  --location=$REGION \
  --project=$PROJECT_ID

gcloud projects add-iam-policy-binding objectViewer \
    --member="serviceAccount:507989925687-compute@developer.gserviceaccount.com" \
    --role="roles/storage.objectViewer"

gcloud projects add-iam-policy-binding 507989925687 \
    --member="serviceAccount:507989925687-compute@developer.gserviceaccount.com" \
    --role="roles/logging.logWriter"

  gcloud projects add-iam-policy-binding project-fec0c39a-f0ab-432a-834     --member="serviceAccount:507989925687-compute@developer.gserviceaccount.com"     --role="roles/artifactregistry.writer"

gcloud projects add-iam-policy-binding project-fec0c39a-f0ab-432a-834 \
    --member="serviceAccount:507989925687-compute@developer.gserviceaccount.com" \
    --role="roles/aiplatform.user"


gcloud builds submit --tag $REGION-docker.pkg.dev/$PROJECT_ID/financial-advisor-repo/$SERVICE_NAME \
  --project=$PROJECT_ID

# Deploy to Cloud Run
gcloud run deploy financial-advisor \
  --image $REGION-docker.pkg.dev/$PROJECT_ID/financial-advisor-repo/$SERVICE_NAME \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_CLOUD_PROJECT=$PROJECT_ID,GOOGLE_CLOUD_LOCATION=$REGION,GOOGLE_GENAI_USE_VERTEXAI=true,a2ui_enabled=true
```

## Access the deployed agent

Once the service is live, open the Cloud Run URL in your browser. The `adk web` UI will be available there, and you can select the `financial_advisor` agent from the UI.

## Notes

- The deployment now uses the ADK web interface rather than a custom FastAPI app.
- The `RunRequest` model in `cloud_run_service.py` is preserved for future reuse.
- If the agent calls Google Search or Vertex AI services, ensure the Cloud Run service account has the right IAM roles and ADC is configured.
