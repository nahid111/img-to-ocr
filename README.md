# OCR Image Text Extraction API

A FastAPI-based REST API that extracts text from JPG images using Google Cloud Vision API. <br/>
The API includes rate limiting, request timeout handling, and comprehensive input validation.

## Features

- Extract text from JPG images with confidence scores
- Google Cloud Vision API integration
- Rate limiting and request timeout protection
- Comprehensive input validation
- Docker support
- Health check endpoints
- Detailed error handling
- API documentation (Swagger/ReDoc)

## Prerequisites

- Python 3.12 or higher
- Docker (optional)
- GCP credentials for VISIONAI api for local development (service-account key file)

## Installation

### Local Development

- Clone the repository:
   ```bash
   git clone https://github.com/yourusername/img-to-ocr.git
   cd img-to-ocr
   ```

- Set up Python environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install uv
   uv sync --frozen
   ```

- Set up environment variables:
   Create a `.env` file with the following variables:
   ```bash
   gcp_sa_path=/path/to/your/service-account-key.json
   ```

- Run the app:
   ```bash
   python -m app.main
   ```

- Invoke using curl
   ```bash
    curl -X POST "http://localhost:8080/extract-text" -F "image=@samples/google.jpg"
   ```

- Api Docs
   ```bash
    http://localhost:8080/docs
   ```

### Using Docker
```bash
docker compose up
```

## Usage
The API exposes the following endpoints:

### Health Check

```http
GET /
GET /health
```

Returns the application status and Google Cloud Vision API availability.

### Extract Text

```http
POST /extract-text
```

Upload a JPG image to extract text.

**Request:**
- Content-Type: multipart/form-data
- Body: image file (JPG only)
- Max file size: 10MB

**Response:**
```json
{
    "success": true,
    "text": "Extracted text content",
    "confidence": 0.95,
    "processing_time_ms": 1234
}
```

## API Documentation

When running in development mode, you can access:
- Swagger UI: http://localhost:8080/docs
- ReDoc: http://localhost:8080/redoc


## Development

### Code Style

The project uses ruff for code formatting and linting:

```bash
# Format code
ruff format .

# Fix linting issues
ruff check . --fix

# Fix import sorting
ruff check . --select I --fix

# Fix unused imports
ruff check . --select I,F401 --fix
```


## Deploying to Goole Cloud
### deploy to cloud run using cli
- Install Google Cloud CLI - [gcloud](https://cloud.google.com/sdk/docs/install-sdk)

- Createb resources and credentials to deploy to cloud run

```bash
# authenticate with cli
gcloud auth login --no-launch-browser


# set project
gcloud projects list
gcloud config set project project_name


# enable required services
gcloud services enable \
    run.googleapis.com \
    containerregistry.googleapis.com \
    vision.googleapis.com


# build and push image
gcloud auth configure-docker

docker build -t gcr.io/PROJECT_NAME/img-to-ocr .

docker push gcr.io/PROJECT_NAME/img-to-ocr

# deploy to cloud runb
gcloud run deploy img-to-ocr-service \
  --image gcr.io/PROJECT_NAME/img-to-ocr \
  --region us-central1 \
  --allow-unauthenticated


# assign roles and permissions to associated service account
gcloud run services describe img-to-ocr-service \
  --region=us-central1 \
  --format="value(spec.template.spec.serviceAccountName)"

gcloud projects add-iam-policy-binding PROJECT_NAME \
  --member="serviceAccount:PROJECT_ID-compute@developer.gserviceaccount.com" \
  --role="roles/visionai.editor"

gcloud projects add-iam-policy-binding PROJECT_NAME \
  --member="serviceAccount:PROJECT_ID-compute@developer.gserviceaccount.com" \
  --role="roles/serviceusage.serviceUsageConsumer"
```