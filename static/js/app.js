// Multi-Modal Assistant Frontend JavaScript
class ChatApp {
    constructor() {
        this.currentThreadId = null;
        this.socket = io();
        this.initializeEventListeners();
        this.loadThreads();
    }

    initializeEventListeners() {
        // Message input
        const messageInput = document.getElementById('message-input');
        messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Image upload
        const imageUploadBtn = document.getElementById('image-upload-btn');
        const imageInput = document.getElementById('image-input');
        
        imageUploadBtn.addEventListener('click', () => {
            imageInput.click();
        });

        imageInput.addEventListener('change', (e) => {
            if (e.target.files[0]) {
                this.uploadImage(e.target.files[0]);
            }
        });

        // New thread button
        document.getElementById('new-thread-btn').addEventListener('click', () => {
            this.createNewThread();
        });

        // Socket events
        this.socket.on('status', (data) => {
            console.log('Socket status:', data);
        });
    }

    async loadThreads() {
        try {
            const threads = await this.getThreads();
            this.renderThreads(threads);
        } catch (error) {
            console.error('Error loading threads:', error);
        }
    }

    renderThreads(threads) {
        const threadsList = document.getElementById('threads-list');
        threadsList.innerHTML = '';

        if (Object.keys(threads).length === 0) {
            threadsList.innerHTML = '<div class="no-threads">No chat threads yet. Start chatting to create one!</div>';
            return;
        }

        // Sort threads by last activity (most recent first)
        const sortedThreads = Object.values(threads).sort((a, b) => {
            return new Date(b.last_activity) - new Date(a.last_activity);
        });

        sortedThreads.forEach(thread => {
            const threadElement = this.createThreadElement(thread);
            threadsList.appendChild(threadElement);
        });
    }

    createThreadElement(thread) {
        const threadDiv = document.createElement('div');
        threadDiv.className = 'thread-item';
        threadDiv.dataset.threadId = thread.id;

        const imageDiv = document.createElement('div');
        imageDiv.className = 'thread-image';
        if (thread.images && thread.images.length > 0) {
            // Show the first image or a count if multiple
            if (thread.images.length === 1) {
                imageDiv.innerHTML = `<img src="${thread.images[0]}" alt="Thread image" style="width: 100%; height: 100%; object-fit: cover; border-radius: 6px;">`;
            } else {
                imageDiv.innerHTML = `<div style="position: relative; width: 100%; height: 100%;">
                    <img src="${thread.images[0]}" alt="Thread image" style="width: 100%; height: 100%; object-fit: cover; border-radius: 6px;">
                    <div style="position: absolute; top: 2px; right: 2px; background: rgba(0,0,0,0.7); color: white; border-radius: 50%; width: 20px; height: 20px; display: flex; align-items: center; justify-content: center; font-size: 10px; font-weight: bold;">${thread.images.length}</div>
                </div>`;
            }
        } else {
            imageDiv.innerHTML = '<i class="fas fa-comment"></i>';
        }

        const infoDiv = document.createElement('div');
        infoDiv.className = 'thread-info';
        infoDiv.innerHTML = `
            <div class="thread-name" data-thread-id="${thread.id}">${thread.name}</div>
            <div class="thread-time">${this.formatTime(thread.last_activity)}</div>
        `;

        // Make thread name editable
        const threadName = infoDiv.querySelector('.thread-name');
        threadName.addEventListener('dblclick', (e) => {
            e.stopPropagation();
            this.editThreadName(thread.id, threadName);
        });

        const deleteBtn = document.createElement('button');
        deleteBtn.className = 'thread-delete-btn';
        deleteBtn.innerHTML = '<i class="fas fa-trash"></i>';
        deleteBtn.title = 'Delete thread';
        deleteBtn.addEventListener('click', (e) => {
            e.stopPropagation(); // Prevent thread selection
            this.deleteThread(thread.id);
        });

        threadDiv.appendChild(imageDiv);
        threadDiv.appendChild(infoDiv);
        threadDiv.appendChild(deleteBtn);

        threadDiv.addEventListener('click', () => {
            this.switchToThread(thread.id);
        });

        return threadDiv;
    }

    async createNewThread() {
        try {
            // Generate name for the current thread if it needs naming
            if (this.currentThreadId) {
                await this.generateNameForThread(this.currentThreadId);
            }

            // First, check if there's an existing empty thread
            const threads = await this.getThreads();
            const emptyThread = this.findEmptyThread(threads);
            
            if (emptyThread) {
                // Focus on existing empty thread
                this.currentThreadId = emptyThread.id;
                this.updateUI();
                this.renderMessages(emptyThread.messages);
            } else {
                // Create new thread only if no empty thread exists
                const response = await fetch('/api/threads', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                });
                const thread = await response.json();
                this.currentThreadId = thread.id;
                this.updateUI();
                this.loadThreads();
            }
        } catch (error) {
            console.error('Error creating thread:', error);
        }
    }

    async getThreads() {
        try {
            const response = await fetch('/api/threads');
            return await response.json();
        } catch (error) {
            console.error('Error loading threads:', error);
            return {};
        }
    }

    findEmptyThread(threads) {
        // Find a thread with no messages
        for (const threadId in threads) {
            const thread = threads[threadId];
            if (thread.messages && thread.messages.length === 0) {
                return thread;
            }
        }
        return null;
    }

    async deleteThread(threadId) {
        // Show confirmation dialog
        const thread = await this.getThread(threadId);
        const threadName = thread ? thread.name : 'this thread';
        
        if (confirm(`Are you sure you want to delete "${threadName}"? This action cannot be undone.`)) {
            try {
                const response = await fetch(`/api/threads/${threadId}`, {
                    method: 'DELETE'
                });

                if (response.ok) {
                    // If we're currently viewing the deleted thread, clear the view
                    if (this.currentThreadId === threadId) {
                        this.currentThreadId = null;
                        this.updateUI();
                        this.renderMessages([]);
                    }
                    
                    // Reload threads list
                    this.loadThreads();
                } else {
                    const error = await response.json();
                    alert(`Error deleting thread: ${error.error || 'Unknown error'}`);
                }
            } catch (error) {
                console.error('Error deleting thread:', error);
                alert('Error deleting thread. Please try again.');
            }
        }
    }

    async getThread(threadId) {
        try {
            const response = await fetch(`/api/threads/${threadId}`);
            if (response.ok) {
                return await response.json();
            }
            return null;
        } catch (error) {
            console.error('Error getting thread:', error);
            return null;
        }
    }

    editThreadName(threadId, nameElement) {
        const currentName = nameElement.textContent;
        const input = document.createElement('input');
        input.type = 'text';
        input.value = currentName;
        input.className = 'thread-name-edit';
        input.style.width = '100%';
        input.style.border = '1px solid #4d4d4f';
        input.style.background = '#2a2b32';
        input.style.color = 'white';
        input.style.padding = '2px 4px';
        input.style.borderRadius = '3px';
        input.style.fontSize = '14px';

        nameElement.innerHTML = '';
        nameElement.appendChild(input);
        input.focus();
        input.select();

        const saveName = async () => {
            const newName = input.value.trim();
            if (newName && newName !== currentName) {
                try {
                    const response = await fetch(`/api/threads/${threadId}/rename`, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ name: newName })
                    });

                    if (response.ok) {
                        nameElement.textContent = newName;
                        this.loadThreads(); // Refresh the list
                    } else {
                        nameElement.textContent = currentName;
                    }
                } catch (error) {
                    console.error('Error renaming thread:', error);
                    nameElement.textContent = currentName;
                }
            } else {
                nameElement.textContent = currentName;
            }
        };

        const cancelEdit = () => {
            nameElement.textContent = currentName;
        };

        input.addEventListener('blur', saveName);
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                saveName();
            } else if (e.key === 'Escape') {
                e.preventDefault();
                cancelEdit();
            }
        });
    }

    async switchToThread(threadId) {
        try {
            // Generate name for the previous thread if it needs naming
            if (this.currentThreadId && this.currentThreadId !== threadId) {
                await this.generateNameForThread(this.currentThreadId);
            }

            const response = await fetch(`/api/threads/${threadId}`);
            const thread = await response.json();
            
            this.currentThreadId = threadId;
            this.updateUI();
            this.renderMessages(thread.messages);
        } catch (error) {
            console.error('Error switching thread:', error);
        }
    }

    async generateNameForThread(threadId) {
        try {
            const response = await fetch(`/api/threads/${threadId}/generate-name`, {
                method: 'POST'
            });
            
            if (response.ok) {
                const result = await response.json();
                if (result.success) {
                    // Refresh the threads list to show the new name
                    this.loadThreads();
                }
            }
        } catch (error) {
            console.error('Error generating thread name:', error);
        }
    }

    updateUI() {
        // Update active thread in sidebar
        document.querySelectorAll('.thread-item').forEach(item => {
            item.classList.remove('active');
            if (item.dataset.threadId === this.currentThreadId) {
                item.classList.add('active');
            }
        });

        // Update chat title
        const chatTitle = document.getElementById('chat-title');
        if (this.currentThreadId) {
            const activeThread = document.querySelector('.thread-item.active');
            if (activeThread) {
                const threadName = activeThread.querySelector('.thread-name').textContent;
                chatTitle.textContent = threadName;
            }
        } else {
            chatTitle.textContent = 'Start a conversation';
        }
    }

    renderMessages(messages) {
        const chatMessages = document.getElementById('chat-messages');
        chatMessages.innerHTML = '';

        if (messages.length === 0) {
            chatMessages.innerHTML = `
                <div class="welcome-message">
                    <h3>Welcome to Multi-Modal Assistant!</h3>
                    <p>Start a conversation by typing a message or uploading an image.</p>
                </div>
            `;
            return;
        }

        messages.forEach(message => {
            const messageElement = this.createMessageElement(message);
            chatMessages.appendChild(messageElement);
        });

        this.scrollToBottom();
    }

    clearWelcomeMessage() {
        const chatMessages = document.getElementById('chat-messages');
        const welcomeMessage = chatMessages.querySelector('.welcome-message');
        if (welcomeMessage) {
            welcomeMessage.remove();
        }
    }

    createMessageElement(message) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${message.role}`;

        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.textContent = message.role === 'user' ? 'U' : 'AI';

        const content = document.createElement('div');
        content.className = 'message-content';
        
        // Handle image messages
        if (message.image) {
            const imageElement = document.createElement('img');
            imageElement.src = message.image;
            imageElement.style.maxWidth = '300px';
            imageElement.style.borderRadius = '8px';
            imageElement.style.marginBottom = '8px';
            imageElement.style.display = 'block';
            content.appendChild(imageElement);
        }
        
        // Add text content if present
        if (message.content) {
            const textElement = document.createElement('div');
            textElement.textContent = message.content;
            content.appendChild(textElement);
        }

        const time = document.createElement('div');
        time.className = 'message-time';
        time.textContent = this.formatTime(message.timestamp);

        content.appendChild(time);
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);

        return messageDiv;
    }

    async sendMessage() {
        const messageInput = document.getElementById('message-input');
        const content = messageInput.value.trim();

        if (!content) return;

        if (!this.currentThreadId) {
            await this.createNewThread();
        }

        // Clear input
        messageInput.value = '';

        // Add user message to UI immediately
        const userMessage = {
            id: Date.now().toString(),
            role: 'user',
            content: content,
            timestamp: new Date().toISOString()
        };

        this.addMessageToUI(userMessage);

        // Show typing indicator
        this.showTypingIndicator();

        try {
            const response = await fetch(`/api/threads/${this.currentThreadId}/messages`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    type: 'text',
                    content: content
                })
            });

            const data = await response.json();
            
            // Remove typing indicator
            this.hideTypingIndicator();
            
            // Add AI response
            this.addMessageToUI(data.ai_message);
            
            // Reload threads to update last activity
            this.loadThreads();
        } catch (error) {
            console.error('Error sending message:', error);
            this.hideTypingIndicator();
        }
    }

    addMessageToUI(message) {
        // Clear welcome message when first message is added
        this.clearWelcomeMessage();
        
        const chatMessages = document.getElementById('chat-messages');
        const messageElement = this.createMessageElement(message);
        chatMessages.appendChild(messageElement);
        this.scrollToBottom();
    }

    showTypingIndicator() {
        const chatMessages = document.getElementById('chat-messages');
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message assistant';
        typingDiv.id = 'typing-indicator';
        
        typingDiv.innerHTML = `
            <div class="message-avatar">AI</div>
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        `;
        
        chatMessages.appendChild(typingDiv);
        this.scrollToBottom();
    }

    hideTypingIndicator() {
        const typingIndicator = document.getElementById('typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    async uploadImage(file) {
        if (!this.currentThreadId) {
            await this.createNewThread();
        }

        const reader = new FileReader();
        reader.onload = async (e) => {
            try {
                const response = await fetch(`/api/threads/${this.currentThreadId}/messages`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        type: 'image',
                        image: e.target.result
                    })
                });

                if (response.ok) {
                    const data = await response.json();
                    
                    // Add image message to conversation
                    this.addMessageToUI(data.image_message);
                    
                    // Reload threads to update thumbnails
                    this.loadThreads();
                }
            } catch (error) {
                console.error('Error uploading image:', error);
            }
        };
        reader.readAsDataURL(file);
    }


    scrollToBottom() {
        const chatMessages = document.getElementById('chat-messages');
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    formatTime(timestamp) {
        const date = new Date(timestamp);
        const now = new Date();
        const diffInHours = (now - date) / (1000 * 60 * 60);

        if (diffInHours < 24) {
            return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        } else {
            return date.toLocaleDateString();
        }
    }
}

// Initialize the app when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new ChatApp();
});

