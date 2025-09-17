# Multi-Modal Assistant - Docker Setup

A Dockerized multi-modal assistant that can analyze both text and images using Ollama's LLaVA model.

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose installed
- At least 8GB RAM (for LLaVA model)
- 10GB+ free disk space

### 1. Clone and Setup
```bash
git clone <your-repo>
cd multimodal-assistant
```

### 2. Start Services
```bash
# Start both Ollama and the application
docker-compose up -d

# Check if services are running
docker-compose ps
```

### 3. Setup LLaVA Model
```bash
# Pull the LLaVA model (this may take 10-15 minutes)
./setup_ollama.sh
```

### 4. Access the Application
Open your browser and go to: **http://localhost:5001**

## 🐳 Docker Services

### Ollama Service
- **Image**: `ollama/ollama:latest`
- **Port**: `11434`
- **Purpose**: Runs the LLaVA AI model
- **Volume**: `ollama_data` (persists model data)

### Application Service
- **Image**: Built from local Dockerfile
- **Port**: `5001`
- **Purpose**: Multi-modal assistant web interface
- **Dependencies**: Waits for Ollama to be healthy

## 📁 Project Structure

```
multimodal-assistant/
├── Dockerfile              # Application container definition
├── docker-compose.yml      # Multi-service orchestration
├── .dockerignore          # Files to exclude from Docker build
├── setup_ollama.sh        # Script to pull LLaVA model
├── app_flask.py           # Main Flask application
├── ollama_client.py       # Ollama API client
├── requirements.txt       # Python dependencies
├── templates/             # HTML templates
└── static/               # CSS and JavaScript files
```

## 🔧 Configuration

### Environment Variables
- `OLLAMA_BASE_URL`: Ollama service URL (default: `http://ollama:11434`)

### Ports
- **5001**: Multi-modal assistant web interface
- **11434**: Ollama API endpoint

## 🛠️ Development

### Rebuild Application
```bash
# Rebuild only the app container
docker-compose build app

# Restart with new build
docker-compose up -d app
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f app
docker-compose logs -f ollama
```

### Access Container Shell
```bash
# Application container
docker exec -it multimodal-assistant bash

# Ollama container
docker exec -it multimodal-ollama bash
```

## 🧪 Testing

### Health Checks
```bash
# Check if services are healthy
docker-compose ps

# Test Ollama API
curl http://localhost:11434/api/tags

# Test application
curl http://localhost:5001/
```

### Manual Model Pull
```bash
# Pull LLaVA model manually
docker exec multimodal-ollama ollama pull llava

# List available models
docker exec multimodal-ollama ollama list
```

## 🗑️ Cleanup

### Stop Services
```bash
docker-compose down
```

### Remove Everything (including data)
```bash
docker-compose down -v
docker system prune -a
```

## 🚨 Troubleshooting

### Common Issues

1. **Out of Memory**
   - Ensure you have at least 8GB RAM
   - Close other applications
   - Consider using a smaller model

2. **Model Download Fails**
   - Check internet connection
   - Ensure Ollama service is running
   - Try manual pull: `docker exec multimodal-ollama ollama pull llava`

3. **Port Conflicts**
   - Change ports in `docker-compose.yml`
   - Check if ports 5001 or 11434 are in use

4. **Application Won't Start**
   - Check logs: `docker-compose logs app`
   - Ensure Ollama is healthy first
   - Verify all files are present

### Debug Commands
```bash
# Check container status
docker-compose ps

# View detailed logs
docker-compose logs --tail=50 app

# Check Ollama models
docker exec multimodal-ollama ollama list

# Test Ollama API
curl -X POST http://localhost:11434/api/generate \
  -H "Content-Type: application/json" \
  -d '{"model": "llava", "prompt": "Hello", "stream": false}'
```

## 📊 Performance

### Resource Requirements
- **Minimum**: 8GB RAM, 4 CPU cores
- **Recommended**: 16GB RAM, 8 CPU cores
- **Storage**: 10GB+ for models and data

### Model Sizes
- **LLaVA**: ~4-7GB (depending on variant)
- **Total**: ~10GB with all dependencies

## 🔒 Security Notes

- Application runs as non-root user
- Ollama data is persisted in named volume
- No sensitive data in container images
- Health checks ensure service availability

## 📝 Next Steps

1. **Custom Models**: Add other Ollama models
2. **Scaling**: Use Docker Swarm or Kubernetes
3. **Monitoring**: Add Prometheus/Grafana
4. **Backup**: Implement model data backup strategy
