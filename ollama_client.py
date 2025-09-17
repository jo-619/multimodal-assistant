# Ollama API helper for multi-modal processing
import requests
import base64
from PIL import Image
import io
import os

class OllamaClient:
    def __init__(self, base_url=None):
        self.base_url = base_url or os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.model = "llava"  # Multi-modal model for image and text processing
    
    def encode_image(self, image_file):
        """Convert uploaded image to base64 string"""
        # Handle both file objects and PIL Image objects
        if hasattr(image_file, 'read'):
            # It's a file object (like from Streamlit file uploader)
            image = Image.open(image_file)
        else:
            # It's already a PIL Image object
            image = image_file
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize if too large (optional optimization)
        max_size = (1024, 1024)
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Convert to base64
        buffer = io.BytesIO()
        image.save(buffer, format='JPEG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return img_str
    
    def analyze_image(self, image_file, question):
        """Send image and question to Ollama for analysis"""
        try:
            # Encode the image (handles both file objects and PIL Image objects)
            img_base64 = self.encode_image(image_file)
            
            # Prepare the request payload
            payload = {
                "model": self.model,
                "prompt": question,
                "images": [img_base64],
                "stream": False
            }
            
            # Make request to Ollama API
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', 'No response received')
            else:
                return f"Error: {response.status_code} - {response.text}"
                
        except requests.exceptions.ConnectionError:
            return "Error: Could not connect to Ollama. Please make sure Ollama is running on localhost:11434"
        except Exception as e:
            return f"Error processing image: {str(e)}"
    
    def analyze_text(self, question):
        """Send text-only question to Ollama for analysis"""
        try:
            # Prepare the request payload for text-only
            payload = {
                "model": "llava",  # LLaVA can handle text-only too
                "prompt": question,
                "stream": False
            }
            
            # Make request to Ollama API
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', 'No response received')
            else:
                return f"Error: {response.status_code} - {response.text}"
                
        except requests.exceptions.ConnectionError:
            return "Error: Could not connect to Ollama. Please make sure Ollama is running on localhost:11434"
        except Exception as e:
            return f"Error processing text: {str(e)}"
    
    def analyze_multiple_images(self, images, question):
        """Analyze multiple images with a question using Ollama"""
        try:
            if not images:
                return "No images provided for analysis."
            
            # Encode all images
            encoded_images = []
            for image in images:
                img_base64 = self.encode_image(image)
                encoded_images.append(img_base64)
            
            # Prepare the request payload with multiple images
            payload = {
                "model": self.model,
                "prompt": question,
                "images": encoded_images,
                "stream": False
            }
            
            # Make request to Ollama API
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=60  # Longer timeout for multiple images
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', 'No response received')
            else:
                return f"Error: {response.status_code} - {response.text}"
                
        except requests.exceptions.ConnectionError:
            return "Error: Could not connect to Ollama. Please make sure Ollama is running on localhost:11434"
        except Exception as e:
            return f"Error processing multiple images: {str(e)}"
    
    def is_ollama_running(self):
        """Check if Ollama service is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False

