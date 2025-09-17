# Multi-Modal Assistant

A powerful multi-modal assistant that can analyze both text and images using Ollama's LLaVA model. Built with Flask, featuring a modern web interface and Docker support.

## 🌟 Features

- **Multi-Modal Analysis**: Process both text and images in conversations
- **Multiple Images**: Upload and analyze multiple images in a single conversation
- **Chat Threads**: Organize conversations with automatic naming and management
- **Modern UI**: Clean, responsive web interface with real-time updates
- **Docker Support**: Easy deployment with Docker Compose
- **Smart Naming**: AI-powered automatic chat thread naming
- **Image Management**: Visual indicators and thumbnails for uploaded images

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/multimodal-assistant.git
cd multimodal-assistant

# Start with Docker
docker-compose up -d

# Setup LLaVA model (one-time)
./setup_ollama.sh

# Test the setup
python3 test_docker.py

# Access the app
open http://localhost:5001
```

### Option 2: Local Development

```bash
# Clone the repository
git clone https://github.com/yourusername/multimodal-assistant.git
cd multimodal-assistant

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start Ollama (install from https://ollama.ai)
ollama serve

# Pull LLaVA model
ollama pull llava

# Run the application
python app_flask.py
```

## 📁 Project Structure

```
multimodal-assistant/
├── app_flask.py              # Main Flask application
├── app.py                    # Streamlit version (legacy)
├── ollama_client.py          # Ollama API client
├── requirements.txt          # Python dependencies
├── Dockerfile               # Docker container definition
├── docker-compose.yml       # Multi-service orchestration
├── setup_ollama.sh          # LLaVA model setup script
├── test_docker.py           # Docker setup testing
├── templates/               # HTML templates
│   └── index.html
├── static/                  # Static assets
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── README.md                # This file
├── README-Docker.md         # Docker documentation
└── .gitignore              # Git ignore rules
```

## 🎯 Usage

### Web Interface

1. **Start a Conversation**: Click "New Thread" or upload an image
2. **Upload Images**: Drag and drop or click to upload multiple images
3. **Ask Questions**: Type questions about your images or general topics
4. **Manage Threads**: View, rename, or delete conversation threads
5. **Multi-Image Analysis**: Upload multiple images and ask comparative questions

### API Endpoints

- `GET /api/threads` - List all conversation threads
- `POST /api/threads` - Create a new thread
- `GET /api/threads/{id}` - Get specific thread
- `DELETE /api/threads/{id}` - Delete thread
- `POST /api/threads/{id}/messages` - Add message to thread
- `POST /api/threads/{id}/rename` - Rename thread
- `POST /api/threads/{id}/generate-name` - Auto-generate thread name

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
- **Dependencies**: Waits for Ollama to be ready

## 🔧 Configuration

### Environment Variables
- `OLLAMA_BASE_URL`: Ollama service URL (default: `http://localhost:11434`)

### Ports
- **5001**: Multi-modal assistant web interface
- **11434**: Ollama API endpoint

## 🧪 Testing

### Docker Setup Test
```bash
python3 test_docker.py
```

### Manual API Testing
```bash
# Test Ollama
curl http://localhost:11434/api/tags

# Test application
curl http://localhost:5001/api/threads
```

## 📊 Requirements

### Minimum System Requirements
- **RAM**: 8GB (for LLaVA model)
- **Storage**: 10GB+ free space
- **CPU**: 4 cores recommended

### Model Sizes
- **LLaVA**: ~4-7GB
- **Total**: ~10GB with all dependencies

## 🛠️ Development

### Adding New Features
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Running Tests
```bash
# Test Docker setup
python3 test_docker.py

# Test API endpoints
curl -X POST http://localhost:5001/api/threads \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Thread"}'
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
   - Try manual pull: `ollama pull llava`

3. **Port Conflicts**
   - Change ports in `docker-compose.yml`
   - Check if ports 5001 or 11434 are in use

4. **Application Won't Start**
   - Check logs: `docker-compose logs app`
   - Ensure Ollama is running first
   - Verify all files are present

### Debug Commands
```bash
# Check container status
docker-compose ps

# View logs
docker-compose logs app
docker-compose logs ollama

# Check Ollama models
docker exec multimodal-ollama ollama list
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 Support

If you encounter any issues or have questions:

1. Check the [troubleshooting section](#-troubleshooting)
2. Search existing [issues](https://github.com/yourusername/multimodal-assistant/issues)
3. Create a new issue with detailed information

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai/) for the LLaVA model
- [Flask](https://flask.palletsprojects.com/) for the web framework
- [Socket.IO](https://socket.io/) for real-time communication
- [PIL/Pillow](https://pillow.readthedocs.io/) for image processing

## 📈 Roadmap

- [ ] Support for more AI models
- [ ] Voice input/output capabilities
- [ ] Advanced image editing features
- [ ] Export conversations
- [ ] User authentication
- [ ] Cloud deployment options

---

**Made with ❤️ for the AI community**
