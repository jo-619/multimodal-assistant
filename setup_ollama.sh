#!/bin/bash

# Setup script to pull LLaVA model for Ollama
echo "Setting up Ollama with LLaVA model..."

# Wait for Ollama to be ready
echo "Waiting for Ollama to start..."
until curl -f http://localhost:11434/api/tags > /dev/null 2>&1; do
    echo "Waiting for Ollama..."
    sleep 2
done

echo "Ollama is ready! Pulling LLaVA model..."

# Pull the LLaVA model
docker exec multimodal-ollama ollama pull llava

echo "Setup complete! LLaVA model is ready."
echo "You can now access the multi-modal assistant at http://localhost:5001"
