# Flask backend for Multi-Modal Assistant
from flask import Flask, render_template, request, jsonify, session
from flask_socketio import SocketIO, emit
import uuid
from datetime import datetime
import base64
import io
from PIL import Image
import json
from ollama_client import OllamaClient

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
socketio = SocketIO(app, cors_allowed_origins="*")

# Initialize Ollama client
ollama_client = OllamaClient()

# In-memory storage for threads (in production, use a database)
threads = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/threads', methods=['GET'])
def get_threads():
    """Get all chat threads"""
    # Convert PIL images to base64 for JSON serialization
    serializable_threads = {}
    for thread_id, thread in threads.items():
        serializable_thread = thread.copy()
        # Convert PIL Images to base64 for JSON serialization
        serializable_images = []
        for image in thread['images']:
            if image:
                buffer = io.BytesIO()
                image.save(buffer, format='JPEG')
                img_str = base64.b64encode(buffer.getvalue()).decode()
                serializable_images.append(f"data:image/jpeg;base64,{img_str}")
        serializable_thread['images'] = serializable_images
        serializable_threads[thread_id] = serializable_thread
    
    return jsonify(serializable_threads)

@app.route('/api/threads', methods=['POST'])
def create_thread():
    """Create a new chat thread"""
    thread_id = str(uuid.uuid4())[:8]
    thread_name = f"Chat {len(threads) + 1}"
    
    threads[thread_id] = {
        'id': thread_id,
        'name': thread_name,
        'images': [],  # Changed from single 'image' to multiple 'images'
        'messages': [],
        'created_at': datetime.now().isoformat(),
        'last_activity': datetime.now().isoformat()
    }
    
    return jsonify(threads[thread_id])

@app.route('/api/threads/<thread_id>', methods=['GET'])
def get_thread(thread_id):
    """Get a specific thread"""
    if thread_id in threads:
        thread = threads[thread_id].copy()
        # Convert PIL Images to base64 for JSON serialization
        serializable_images = []
        for image in thread['images']:
            if image:
                buffer = io.BytesIO()
                image.save(buffer, format='JPEG')
                img_str = base64.b64encode(buffer.getvalue()).decode()
                serializable_images.append(f"data:image/jpeg;base64,{img_str}")
        thread['images'] = serializable_images
        return jsonify(thread)
    return jsonify({'error': 'Thread not found'}), 404

@app.route('/api/threads/<thread_id>', methods=['DELETE'])
def delete_thread(thread_id):
    """Delete a specific thread"""
    if thread_id in threads:
        del threads[thread_id]
        return jsonify({'success': True, 'message': 'Thread deleted successfully'})
    return jsonify({'error': 'Thread not found'}), 404

@app.route('/api/threads/<thread_id>/rename', methods=['POST'])
def rename_thread(thread_id):
    """Rename a specific thread"""
    if thread_id in threads:
        data = request.get_json()
        new_name = data.get('name', '').strip()
        
        if new_name:
            threads[thread_id]['name'] = new_name
            threads[thread_id]['last_activity'] = datetime.now().isoformat()
            return jsonify({'success': True, 'message': 'Thread renamed successfully'})
        else:
            return jsonify({'error': 'Name cannot be empty'}), 400
    return jsonify({'error': 'Thread not found'}), 404

@app.route('/api/threads/<thread_id>/generate-name', methods=['POST'])
def generate_thread_name(thread_id):
    """Generate a name for a thread based on its content"""
    if thread_id in threads:
        thread = threads[thread_id]
        
        # Only generate name if it needs naming and hasn't been customized
        if (thread.get('needs_naming', False) and 
            thread['name'].startswith('Chat ')):
            
            generated_name = generate_chat_name(thread['messages'])
            if generated_name:
                thread['name'] = generated_name
                thread['needs_naming'] = False  # Mark as named
                thread['last_activity'] = datetime.now().isoformat()
                return jsonify({'success': True, 'name': generated_name})
        
        return jsonify({'success': False, 'message': 'Thread does not need naming'})
    return jsonify({'error': 'Thread not found'}), 404

@app.route('/api/threads/<thread_id>/messages', methods=['POST'])
def add_message(thread_id):
    """Add a message to a thread"""
    if thread_id not in threads:
        return jsonify({'error': 'Thread not found'}), 404
    
    data = request.get_json()
    message_type = data.get('type', 'text')
    content = data.get('content', '')
    
    if message_type == 'text':
        # Add user message
        user_message = {
            'id': str(uuid.uuid4()),
            'role': 'user',
            'content': content,
            'timestamp': datetime.now().isoformat()
        }
        threads[thread_id]['messages'].append(user_message)
        threads[thread_id]['last_activity'] = datetime.now().isoformat()
        
        # Generate AI response
        if threads[thread_id]['images']:
            response = ollama_client.analyze_multiple_images(threads[thread_id]['images'], content)
        else:
            response = ollama_client.analyze_text(content)
        
        ai_message = {
            'id': str(uuid.uuid4()),
            'role': 'assistant',
            'content': response,
            'timestamp': datetime.now().isoformat()
        }
        threads[thread_id]['messages'].append(ai_message)
        threads[thread_id]['last_activity'] = datetime.now().isoformat()
        
        # Mark thread as needing name generation when user moves away
        if (len(threads[thread_id]['messages']) == 2 and 
            threads[thread_id]['name'].startswith('Chat ')):
            threads[thread_id]['needs_naming'] = True
        
        return jsonify({
            'user_message': user_message,
            'ai_message': ai_message
        })
    
    elif message_type == 'image':
        # Handle image upload
        image_data = data.get('image')
        if image_data:
            # Decode base64 image
            image_bytes = base64.b64decode(image_data.split(',')[1])
            image = Image.open(io.BytesIO(image_bytes))
            
            # Add image to thread's images list
            threads[thread_id]['images'].append(image)
            threads[thread_id]['last_activity'] = datetime.now().isoformat()
            
            # Add image message to conversation
            image_message = {
                'id': str(uuid.uuid4()),
                'role': 'user',
                'content': 'Image uploaded',
                'image': image_data,
                'timestamp': datetime.now().isoformat()
            }
            threads[thread_id]['messages'].append(image_message)
            
            return jsonify({
                'success': True, 
                'message': 'Image uploaded successfully',
                'image_message': image_message
            })
    
        return jsonify({'error': 'Invalid message type'}), 400

def generate_chat_name(messages):
    """Generate a chat name based on the conversation content"""
    if not messages or len(messages) < 2:
        return None
    
    # Get the first few messages to understand the topic
    first_messages = messages[:3]
    content = " ".join([msg.get('content', '') for msg in first_messages if msg.get('content')])
    
    if not content.strip():
        return None
    
    # Use Ollama to generate a short, descriptive name
    try:
        prompt = f"Based on this conversation, generate a short, descriptive title (max 4 words): {content[:200]}"
        response = ollama_client.analyze_text(prompt)
        
        # Clean up the response
        name = response.strip().replace('"', '').replace("'", '')
        if len(name) > 30:
            name = name[:30] + "..."
        
        return name if name else None
    except:
        return None

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('status', {'msg': 'Connected to server'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5001)

