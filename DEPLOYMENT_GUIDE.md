# 🚀 Production Deployment Checklist

## Pre-Deployment Verification

### ✅ System Requirements
- [ ] Python 3.8+ installed
- [ ] 8GB+ RAM available
- [ ] 10GB+ disk space (for models)
- [ ] GPU available (optional, recommended for faster OCR)

### ✅ Dependencies Installed
```bash
pip install -r requirements.txt
python verify_setup.py  # Run verification
```

### ✅ Models Trained
- [ ] Fraud detection model: `models/fraud_model.pkl`
- [ ] Anomaly detection model: `models/anomaly_model.pkl`
- [ ] RAG index: `models/policy_faiss.index`
- [ ] TR-OCR model downloaded (~1.5GB)

### ✅ Configuration Files
- [ ] `config/policy.json` - Policy rules configured
- [ ] `config/policy_clauses.txt` - Policy documentation
- [ ] `.env` file created (if using environment variables)

### ✅ Testing Complete
```bash
python test_ocr_pipeline.py  # Run all OCR tests
python test_claims_examples.py  # Run claim tests
```

---

## Production Configuration

### 1. Environment Variables

Create `.env` file:
```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Model Paths
FRAUD_MODEL_PATH=models/fraud_model.pkl
ANOMALY_MODEL_PATH=models/anomaly_model.pkl
POLICY_PATH=config/policy.json
POLICY_DOC_PATH=config/policy_clauses.txt

# OCR Configuration
OCR_METHOD=trocr  # or easyocr
OCR_DEVICE=cuda  # or cpu

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# CORS
ALLOWED_ORIGINS=["https://yourdomain.com"]

# Rate Limiting
MAX_REQUESTS_PER_MINUTE=60
```

### 2. Update app.py for Production

Add logging:
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

Add rate limiting:
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/submit-claim-ocr")
@limiter.limit("10/minute")
async def submit_claim_with_ocr(...):
    ...
```

Add file size limits:
```python
from fastapi import File, UploadFile

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

async def validate_file_size(file: UploadFile):
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(400, "File too large")
    await file.seek(0)
    return file
```

### 3. Security Hardening

Install security packages:
```bash
pip install python-jose[cryptography] passlib[bcrypt]
```

Add authentication:
```python
from fastapi.security import HTTPBearer
from jose import JWTError, jwt

security = HTTPBearer()

@app.post("/submit-claim-ocr")
async def submit_claim_with_ocr(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    ...
):
    token = credentials.credentials
    # Verify token
    ...
```

---

## Deployment Options

### Option 1: Local/VM Deployment

#### Using Uvicorn (Recommended)

```bash
# Production mode with workers
uvicorn app:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --log-level info \
  --access-log \
  --proxy-headers
```

#### Using Gunicorn + Uvicorn

```bash
pip install gunicorn

gunicorn app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120 \
  --access-logfile logs/access.log \
  --error-logfile logs/error.log
```

#### As systemd Service

Create `/etc/systemd/system/claims-api.service`:
```ini
[Unit]
Description=Health Insurance Claims Processing API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/Demo-Agent
Environment="PATH=/path/to/Demo-Agent/virtual/bin"
ExecStart=/path/to/Demo-Agent/virtual/bin/uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable claims-api
sudo systemctl start claims-api
sudo systemctl status claims-api
```

---

### Option 2: Docker Deployment

#### Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download TR-OCR model during build
RUN python -c "from transformers import TrOCRProcessor, VisionEncoderDecoderModel; \
    TrOCRProcessor.from_pretrained('microsoft/trocr-base-printed'); \
    VisionEncoderDecoderModel.from_pretrained('microsoft/trocr-base-printed')"

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

#### Create docker-compose.yml

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./config:/app/config
      - ./models:/app/models
      - ./logs:/app/logs
    environment:
      - API_WORKERS=4
      - OCR_DEVICE=cpu
    restart: always
    deploy:
      resources:
        limits:
          memory: 8G
        reservations:
          memory: 4G
```

#### Build and Run

```bash
# Build image
docker-compose build

# Run container
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

---

### Option 3: AWS Deployment

#### AWS EC2

1. **Launch EC2 Instance**
   - Instance type: t3.xlarge (4 vCPU, 16GB RAM)
   - OS: Ubuntu 22.04 LTS
   - Security Group: Open port 8000

2. **Setup**
   ```bash
   # SSH to instance
   ssh -i key.pem ubuntu@<ec2-ip>
   
   # Install dependencies
   sudo apt update
   sudo apt install python3-pip python3-venv nginx
   
   # Clone and setup
   git clone <your-repo>
   cd Demo-Agent
   python3 -m venv virtual
   source virtual/bin/activate
   pip install -r requirements.txt
   
   # Train models
   python data/generate_fraud_dataset.py
   python models/train_fraud_model.py
   python models/train_anomaly_model.py
   
   # Start service
   uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
   ```

3. **Configure Nginx**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           client_max_body_size 20M;
       }
   }
   ```

#### AWS Lambda + API Gateway (Serverless)

⚠️ **Note**: Not recommended for OCR (too slow, size limits)

For serverless, consider:
- AWS Textract for OCR
- Lambda for processing
- S3 for file storage

---

### Option 4: Google Cloud Run

```bash
# Install gcloud CLI
gcloud init

# Build and deploy
gcloud builds submit --tag gcr.io/PROJECT_ID/claims-api
gcloud run deploy claims-api \
  --image gcr.io/PROJECT_ID/claims-api \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 8Gi \
  --timeout 300s \
  --port 8000
```

---

### Option 5: Azure App Service

```bash
# Login to Azure
az login

# Create resource group
az group create --name claims-api-rg --location eastus

# Create App Service plan
az appservice plan create \
  --name claims-api-plan \
  --resource-group claims-api-rg \
  --is-linux \
  --sku P2V2

# Deploy
az webapp up \
  --name claims-api \
  --resource-group claims-api-rg \
  --runtime "PYTHON:3.9"
```

---

## Post-Deployment

### 1. Monitoring Setup

#### Install monitoring tools
```bash
pip install prometheus-fastapi-instrumentator
```

#### Add to app.py
```python
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

#### Metrics endpoint
- Available at: `/metrics`
- Integrate with Prometheus/Grafana

### 2. Logging

#### Structured logging
```python
import json
import logging

logger = logging.getLogger(__name__)

@app.post("/submit-claim-ocr")
async def submit_claim_with_ocr(...):
    logger.info(json.dumps({
        "event": "claim_submission",
        "policy_id": policy_id,
        "ocr_method": ocr_method,
        "timestamp": datetime.now().isoformat()
    }))
    ...
```

#### Log aggregation
- **ELK Stack**: Elasticsearch + Logstash + Kibana
- **CloudWatch**: For AWS
- **Cloud Logging**: For GCP

### 3. Health Checks

Add comprehensive health check:
```python
@app.get("/health")
async def health_check():
    checks = {
        "api": "healthy",
        "models_loaded": claims_agent is not None,
        "disk_space": get_disk_space(),
        "memory": get_memory_usage()
    }
    
    status = "healthy" if all(checks.values()) else "unhealthy"
    
    return {
        "status": status,
        "checks": checks,
        "timestamp": datetime.now().isoformat()
    }
```

### 4. Performance Testing

#### Load testing with Locust
```bash
pip install locust
```

Create `locustfile.py`:
```python
from locust import HttpUser, task, between

class ClaimUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def submit_claim(self):
        with open("test_claim.jpg", "rb") as f:
            files = {"claim_image": ("claim.jpg", f, "image/jpeg")}
            data = {"policy_id": "IL-778-21"}
            self.client.post("/submit-claim-ocr", files=files, data=data)
```

Run test:
```bash
locust -f locustfile.py --host=http://localhost:8000
```

### 5. Backup Strategy

```bash
# Backup models and config
tar -czf backup-$(date +%Y%m%d).tar.gz models/ config/

# Copy to S3 (AWS)
aws s3 cp backup-*.tar.gz s3://your-bucket/backups/

# Scheduled backups (crontab)
0 2 * * * /path/to/backup-script.sh
```

---

## Performance Optimization

### 1. Model Optimization

#### Use ONNX for faster inference
```bash
pip install onnx onnxruntime
```

Convert model:
```python
import torch
import onnx

# Convert PyTorch to ONNX
torch.onnx.export(model, dummy_input, "model.onnx")
```

### 2. Caching

Add Redis for caching:
```bash
pip install redis
```

```python
import redis

redis_client = redis.Redis(host='localhost', port=6379)

@app.post("/submit-claim-ocr")
async def submit_claim_with_ocr(...):
    # Check cache
    cache_key = f"ocr:{hash(image_bytes)}"
    cached = redis_client.get(cache_key)
    
    if cached:
        return json.loads(cached)
    
    # Process and cache
    result = process_claim(...)
    redis_client.setex(cache_key, 3600, json.dumps(result))
    
    return result
```

### 3. Batch Processing

Enable batch API:
```python
@app.post("/batch-claims-ocr")
async def batch_claims_ocr(files: List[UploadFile]):
    results = []
    for file in files:
        result = process_claim(await file.read())
        results.append(result)
    return results
```

---

## Security Checklist

- [ ] HTTPS enabled (SSL/TLS certificate)
- [ ] API authentication (JWT/OAuth)
- [ ] Rate limiting configured
- [ ] File upload validation (size, type)
- [ ] Input sanitization
- [ ] CORS properly configured
- [ ] Secrets in environment variables (not code)
- [ ] Regular security updates
- [ ] Firewall rules configured
- [ ] Database credentials secured

---

## Cost Estimation

### AWS EC2 (t3.xlarge)
- **Instance**: ~$150/month
- **Storage**: ~$10/month (100GB)
- **Bandwidth**: ~$50/month (500GB)
- **Total**: ~$210/month

### Google Cloud Run
- **Compute**: ~$0.10/request (avg)
- **Storage**: ~$20/month
- **Estimated**: ~$100-300/month (for 1000-3000 requests/day)

### Azure App Service (P2V2)
- **App Service**: ~$200/month
- **Storage**: ~$10/month
- **Total**: ~$210/month

---

## Maintenance

### Weekly
- [ ] Check logs for errors
- [ ] Monitor API response times
- [ ] Review failed requests

### Monthly
- [ ] Update dependencies
- [ ] Retrain models with new data
- [ ] Performance analysis
- [ ] Security audit

### Quarterly
- [ ] Model performance review
- [ ] User feedback analysis
- [ ] Feature improvements
- [ ] Disaster recovery test

---

## Rollback Plan

If deployment fails:

1. **Keep old version running**
2. **Test new version in staging**
3. **Blue-green deployment**
   ```bash
   # Run new version on different port
   uvicorn app:app --port 8001
   
   # Test
   curl http://localhost:8001/health
   
   # Switch nginx to new port
   # Rollback: Switch back to 8000
   ```

---

## Support & Monitoring

### Monitoring Dashboards
- **Uptime**: Use UptimeRobot or Pingdom
- **Performance**: Grafana + Prometheus
- **Logs**: ELK Stack or CloudWatch
- **Errors**: Sentry

### Alerting
```python
# Email alerts for critical errors
import smtplib

def send_alert(error):
    msg = f"Subject: API Critical Error\n\n{error}"
    smtp = smtplib.SMTP('smtp.gmail.com', 587)
    smtp.sendmail(from_addr, to_addr, msg)
```

---

## Deployment Checklist Summary

- [x] System requirements met
- [x] Dependencies installed
- [x] Models trained
- [x] Configuration files ready
- [x] Testing complete
- [x] Production config set
- [x] Security hardened
- [x] Deployment method chosen
- [x] Monitoring setup
- [x] Logging configured
- [x] Health checks added
- [x] Performance tested
- [x] Backup strategy defined
- [x] Rollback plan ready

---

**Ready for Production! 🚀**

For issues, refer to documentation or run `python verify_setup.py`
