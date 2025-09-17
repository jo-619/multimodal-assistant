# Streamlit frontend for Multi-Modal Assistant
import streamlit as st
from ollama_client import OllamaClient
import time
from datetime import datetime
import uuid

def initialize_session_state():
    """Initialize session state variables"""
    if 'threads' not in st.session_state:
        st.session_state.threads = {}
    if 'current_thread_id' not in st.session_state:
        st.session_state.current_thread_id = None
    if 'ollama_client' not in st.session_state:
        st.session_state.ollama_client = OllamaClient()
    if 'show_file_uploader' not in st.session_state:
        st.session_state.show_file_uploader = False

def create_new_thread(image_file, first_question=None):
    """Create a new chat thread"""
    thread_id = str(uuid.uuid4())[:8]
    thread_name = f"Chat {len(st.session_state.threads) + 1}"
    
    st.session_state.threads[thread_id] = {
        'name': thread_name,
        'image': image_file,
        'messages': [],
        'created_at': datetime.now(),
        'last_activity': datetime.now()
    }
    
    if first_question:
        add_user_message(thread_id, first_question)
        response = st.session_state.ollama_client.analyze_image(image_file, first_question)
        add_assistant_message(thread_id, response)
    
    return thread_id

def get_current_thread():
    """Get the current active thread"""
    if st.session_state.current_thread_id and st.session_state.current_thread_id in st.session_state.threads:
        return st.session_state.threads[st.session_state.current_thread_id]
    return None

def display_chat_messages(thread):
    """Display chat messages in a thread-like format"""
    if not thread:
        return
        
    for message in thread['messages']:
        with st.chat_message(message["role"]):
            if message["role"] == "user":
                st.write(message["content"])
            else:
                st.write(message["content"])

def add_user_message(thread_id, content):
    """Add user message to chat history"""
    if thread_id in st.session_state.threads:
        st.session_state.threads[thread_id]['messages'].append({"role": "user", "content": content})
        st.session_state.threads[thread_id]['last_activity'] = datetime.now()

def add_assistant_message(thread_id, content):
    """Add assistant message to chat history"""
    if thread_id in st.session_state.threads:
        st.session_state.threads[thread_id]['messages'].append({"role": "assistant", "content": content})
        st.session_state.threads[thread_id]['last_activity'] = datetime.now()

def display_thread_sidebar():
    """Display the left sidebar with thread list"""
    with st.sidebar:
        st.header("💬 Chat Threads")
        
        # New thread button
        if st.button("➕ New Thread", use_container_width=True):
            st.session_state.current_thread_id = None
            st.rerun()
        
        st.divider()
        
        # Display existing threads
        if st.session_state.threads:
            # Sort threads by last activity (most recent first)
            sorted_threads = sorted(
                st.session_state.threads.items(),
                key=lambda x: x[1]['last_activity'],
                reverse=True
            )
            
            for thread_id, thread in sorted_threads:
                # Thread button with image thumbnail
                col1, col2 = st.columns([1, 3])
                
                with col1:
                    if thread['image']:
                        st.image(thread['image'], width=40)
                    else:
                        st.write("📷")
                
                with col2:
                    if st.button(
                        f"{thread['name']}\n{thread['last_activity'].strftime('%H:%M')}",
                        key=f"thread_{thread_id}",
                        use_container_width=True
                    ):
                        st.session_state.current_thread_id = thread_id
                        st.rerun()
        else:
            st.info("No chat threads yet. Start chatting to create one!")

def display_chat_with_image_upload():
    """Display chat interface with image upload capability"""
    current_thread = get_current_thread()
    
    if current_thread is None:
        # No active thread - show welcome message
        st.title("🤖 Multi-Modal Assistant")
        st.write("Start a conversation by typing a message or uploading an image!")
        
        # Show current image if any
        if 'temp_image' in st.session_state and st.session_state.temp_image:
            st.image(st.session_state.temp_image, caption="Current Image", width=200)
    else:
        # Active thread - show thread info
        st.title(f"💬 {current_thread['name']}")
        
        # Display current image
        if current_thread['image']:
            st.image(current_thread['image'], caption="Current Image", width=200)
    
    # Display chat messages
    if current_thread:
        display_chat_messages(current_thread)
    
    # Custom chat input with image upload
    st.markdown("---")
    
    # Create a ChatGPT-like input area
    st.markdown("**Type your message:**")
    
    # Create a single row with text input and image upload side by side
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_input = st.text_input(
            "Message input",
            key="chat_input",
            placeholder="Ask a question or describe what you want to know...",
            label_visibility="collapsed"
        )
    
    with col2:
        # Image upload button - hidden file input with custom button
        st.markdown("<div style='margin-top: 8px;'>", unsafe_allow_html=True)
        
        # Use a button to trigger file upload
        if st.button("📷", key="image_btn", help="Upload an image"):
            st.session_state.show_file_uploader = True
        
        # Show file uploader only when button is clicked
        if st.session_state.get('show_file_uploader', False):
            uploaded_file = st.file_uploader(
                "Choose an image",
                type=['png', 'jpg', 'jpeg'],
                key="image_upload_inline",
                help="Upload an image",
                label_visibility="collapsed"
            )
            if uploaded_file is not None:
                st.session_state.show_file_uploader = False
        else:
            uploaded_file = None
            
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Handle image upload
    if uploaded_file is not None:
        if current_thread is None:
            # Create new thread with image
            thread_id = create_new_thread(uploaded_file)
            st.session_state.current_thread_id = thread_id
            st.rerun()
        else:
            # Update current thread with new image
            st.session_state.threads[st.session_state.current_thread_id]['image'] = uploaded_file
            st.rerun()
    
    # Handle text input
    if user_input and user_input.strip():
        if current_thread is None:
            # Create new thread with text message
            thread_id = create_new_thread(None, user_input)
            st.session_state.current_thread_id = thread_id
        else:
            # Add message to current thread
            add_user_message(st.session_state.current_thread_id, user_input)
            
            # Generate response
            with st.spinner("Thinking..."):
                if current_thread['image']:
                    response = st.session_state.ollama_client.analyze_image(
                        current_thread['image'], 
                        user_input
                    )
                else:
                    response = "I'd be happy to help! Please upload an image so I can provide more specific assistance."
                
                add_assistant_message(st.session_state.current_thread_id, response)
        
        # Rerun to clear the input
        st.rerun()

def main():
    st.set_page_config(
        page_title="Multi-Modal Assistant",
        page_icon="🤖",
        layout="wide"
    )
    
    # Initialize session state
    initialize_session_state()
    
    # Create two-column layout
    col1, col2 = st.columns([1, 3], gap="small")
    
    with col1:
        # Left sidebar for thread management
        display_thread_sidebar()
    
    with col2:
        # Main chat area with integrated image upload
        display_chat_with_image_upload()

if __name__ == "__main__":
    main()
