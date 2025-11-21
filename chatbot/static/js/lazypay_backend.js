// LazyPay App - Integrated with Flask Backend
// API Configuration
const API_BASE_URL = window.location.origin;
let currentSessionId = null;

// Authentication Check
function checkAuth() {
    const authToken = localStorage.getItem('lazypay_auth');
    if (!authToken) {
        window.location.href = '/lazypay/login';
        return false;
    }
    
    // Load user info
    const userInfo = JSON.parse(localStorage.getItem('lazypay_user') || '{}');
    console.log('Logged in as:', userInfo.name || userInfo.mobile);
    
    return true;
}

// Logout Function
function logout() {
    localStorage.removeItem('lazypay_auth');
    localStorage.removeItem('lazypay_user');
    window.location.href = '/lazypay/login';
}

// Chat Widget Functions
let chatOpen = false;
let currentChatId = null;
let currentMessages = [];

function toggleChat() {
    const chatWidget = document.getElementById('chatWidget');
    const chatFloatWrapper = document.querySelector('.chat-float-wrapper');
    const chatBadge = document.querySelector('.chat-badge');
    
    chatOpen = !chatOpen;
    
    if (chatOpen) {
        chatWidget.classList.add('active');
        if (chatFloatWrapper) {
            chatFloatWrapper.style.display = 'none';
        }
        if (chatBadge) {
            chatBadge.style.display = 'none';
        }
        
        // Focus on input
        setTimeout(() => {
            document.getElementById('chatInput').focus();
        }, 300);
    } else {
        chatWidget.classList.remove('active');
        if (chatFloatWrapper) {
            chatFloatWrapper.style.display = 'block';
        }
    }
}

function switchChatTab(tab) {
    const tabs = document.querySelectorAll('.chat-tab');
    const chatMessages = document.getElementById('chatMessages');
    const chatHistory = document.getElementById('chatHistory');
    const chatInputContainer = document.getElementById('chatInputContainer');
    
    tabs.forEach(t => t.classList.remove('active'));
    
    if (tab === 'current') {
        tabs[0].classList.add('active');
        chatMessages.classList.add('active');
        chatHistory.style.display = 'none';
        chatInputContainer.style.display = 'flex';
    } else if (tab === 'history') {
        tabs[1].classList.add('active');
        chatMessages.classList.remove('active');
        chatHistory.style.display = 'block';
        chatInputContainer.style.display = 'none';
        loadChatHistory();
    }
}

// Send message to Flask backend
async function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Add user message to UI
    addMessage(message, 'user');
    input.value = '';
    
    // Save to current session
    currentMessages.push({
        text: message,
        type: 'user',
        timestamp: Date.now()
    });
    
    // Show typing indicator
    showTypingIndicator();
    
    try {
        // Call Flask backend
        const authToken = localStorage.getItem('lazypay_auth');
        const response = await fetch(`${API_BASE_URL}/api/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({
                message: message,
                session_id: currentSessionId
            })
        });
        
        hideTypingIndicator();
        
        if (!response.ok) {
            throw new Error('Failed to get response');
        }
        
        const data = await response.json();
        
        // Update session ID
        if (data.session_id) {
            currentSessionId = data.session_id;
        }
        
        // Add bot response
        addMessage(data.response, 'bot');
        
        // Save bot response
        currentMessages.push({
            text: data.response,
            type: 'bot',
            timestamp: Date.now()
        });
        
    } catch (error) {
        hideTypingIndicator();
        console.error('Error:', error);
        addMessage('Sorry, I encountered an error. Please try again.', 'bot');
    }
}

function sendQuickReply(message) {
    document.getElementById('chatInput').value = message;
    sendMessage();
}

// Format markdown to HTML
function formatMarkdown(text) {
    if (!text) return '';
    
    // Escape HTML first to prevent XSS
    let html = text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');
    
    // Headers (## Header)
    html = html.replace(/^## (.*?)$/gm, '<h3 class="msg-heading">$1</h3>');
    html = html.replace(/^### (.*?)$/gm, '<h4 class="msg-subheading">$1</h4>');
    
    // Bold (**text**)
    html = html.replace(/\*\*([^\*]+)\*\*/g, '<strong>$1</strong>');
    
    // Bullet points (• or -)
    html = html.replace(/^[•\-] (.+)$/gm, '<li>$1</li>');
    
    // Wrap consecutive list items in <ul>
    html = html.replace(/(<li>.*<\/li>\n?)+/g, function(match) {
        return '<ul class="msg-list">' + match + '</ul>';
    });
    
    // Checkmarks (✅, ✓)
    html = html.replace(/^✅ (.+)$/gm, '<div class="msg-check">✅ $1</div>');
    html = html.replace(/^✓ (.+)$/gm, '<div class="msg-check">✓ $1</div>');
    
    // Warning/Alert (⚠️, ❌)
    html = html.replace(/^⚠️ (.+)$/gm, '<div class="msg-warning">⚠️ $1</div>');
    html = html.replace(/^❌ (.+)$/gm, '<div class="msg-alert">❌ $1</div>');
    
    // Emojis at start of line with text (🔄, ⏸️, etc)
    html = html.replace(/^([🔄⏸️📋📊💡🎯📧⏱️🔒💳✨🚀📍]) (.+)$/gm, '<div class="msg-icon-text"><span class="msg-emoji">$1</span> $2</div>');
    
    // Line breaks
    html = html.replace(/\n\n/g, '<br><br>');
    html = html.replace(/\n/g, '<br>');
    
    return html;
}

function addMessage(text, type) {
    const messagesContainer = document.getElementById('chatMessages');
    const time = new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    
    const avatar = type === 'bot' 
        ? `<div class="message-avatar"><img src="${API_BASE_URL}/static/images/chat%20bot.png" alt="Bot" class="bot-avatar-img"></div>`
        : '<div class="message-avatar"><i class="fas fa-user"></i></div>';
    
    // Format bot messages with markdown, keep user messages as plain text
    const formattedText = type === 'bot' ? formatMarkdown(text) : text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    
    messageDiv.innerHTML = `
        ${avatar}
        <div class="message-content">
            <div class="message-text">${formattedText}</div>
            <div class="message-time">${time}</div>
        </div>
    `;
    
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function showTypingIndicator() {
    const messagesContainer = document.getElementById('chatMessages');
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message bot-message';
    typingDiv.id = 'typingIndicator';
    typingDiv.innerHTML = `
        <div class="message-avatar"><img src="${API_BASE_URL}/static/images/chat%20bot.png" alt="Bot" class="bot-avatar-img"></div>
        <div class="message-content">
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
    `;
    messagesContainer.appendChild(typingDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typingIndicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

function handleChatKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

// Chat History Functions
function saveChatSession() {
    // Chat history is saved on backend automatically
    console.log('Chat session saved on backend');
}

async function loadChatHistory() {
    const historyContainer = document.getElementById('chatHistory');
    historyContainer.innerHTML = '<div class="loading">Loading chat history...</div>';
    
    try {
        const authToken = localStorage.getItem('lazypay_auth');
        const response = await fetch(`${API_BASE_URL}/api/sessions`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to load sessions');
        }
        
        const data = await response.json();
        const sessions = data.sessions || [];
        
        if (sessions.length === 0) {
            historyContainer.innerHTML = '<div class="history-empty">No chat history yet. Start a new conversation!</div>';
            return;
        }
        
        // Build HTML for sessions
        let html = '<div class="history-list">';
        sessions.forEach(session => {
            const date = new Date(session.created_at);
            const timeAgo = formatTimeAgo(date.getTime());
            const firstQuery = session.preview || 'No messages';
            
            html += `
                <div class="history-item" onclick="restoreChat('${session.session_id}')">
                    <div class="history-item-header">
                        <div class="history-item-time">${timeAgo}</div>
                        <button class="history-delete-btn" onclick="deleteChat('${session.session_id}', event)" title="Delete conversation">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                    <div class="history-item-preview">${firstQuery}</div>
                </div>
            `;
        });
        html += '</div>';
        
        historyContainer.innerHTML = html;
        
    } catch (error) {
        console.error('Error loading chat history:', error);
        historyContainer.innerHTML = '<div class="history-error">Failed to load chat history. Please try again.</div>';
    }
}

async function restoreChat(sessionId) {
    console.log('Restoring chat:', sessionId);
    
    // Load messages for this session (but don't change the current session ID)
    try {
        const authToken = localStorage.getItem('lazypay_auth');
        const response = await fetch(`${API_BASE_URL}/api/history/${sessionId}`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to load session history');
        }
        
        const data = await response.json();
        const messages = data.messages || [];
        
        // Clear current messages and load history
        const messagesContainer = document.getElementById('chatMessages');
        messagesContainer.innerHTML = '';
        
        messages.forEach(msg => {
            addMessage(msg.content, msg.role === 'user' ? 'user' : 'bot');
        });
        
        // Switch to current chat tab
        switchChatTab('current');
        
    } catch (error) {
        console.error('Error restoring chat:', error);
        alert('Failed to restore chat session. Please try again.');
    }
}

async function deleteChat(sessionId, event) {
    event.stopPropagation();
    
    try {
        const authToken = localStorage.getItem('lazypay_auth');
        const response = await fetch(`${API_BASE_URL}/api/session/${sessionId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (!response.ok) {
            throw new Error('Failed to delete session');
        }
        
        const data = await response.json();
        
        if (data.success) {
            // Reload the history to reflect the deletion
            loadChatHistory();
            console.log('Session deleted successfully:', sessionId);
        } else {
            console.error('Failed to delete conversation');
        }
        
    } catch (error) {
        console.error('Error deleting chat:', error);
    }
}

function formatTimeAgo(timestamp) {
    const now = Date.now();
    const diff = now - timestamp;
    
    const seconds = Math.floor(diff / 1000);
    const minutes = Math.floor(seconds / 60);
    const hours = Math.floor(minutes / 60);
    const days = Math.floor(hours / 24);
    
    if (seconds < 60) return 'Just now';
    if (minutes < 60) return `${minutes}m ago`;
    if (hours < 24) return `${hours}h ago`;
    return `${days}d ago`;
}

function startNewChat() {
    currentChatId = Date.now().toString();
    currentSessionId = null;
    currentMessages = [];
    const messagesContainer = document.getElementById('chatMessages');
    messagesContainer.innerHTML = `
        <div class="message bot-message">
            <div class="message-avatar">
                <img src="${API_BASE_URL}/static/images/chat%20bot.png" alt="Bot" class="bot-avatar-img">
            </div>
            <div class="message-content">
                <div class="message-text">Hi! 👋 I'm your LazyPay Assistant. How can I help you today?</div>
                <div class="message-time">${new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}</div>
            </div>
        </div>
        <div class="quick-replies">
            <button class="quick-reply-btn" onclick="sendQuickReply('Check my dues')">💰 Check my dues</button>
            <button class="quick-reply-btn" onclick="sendQuickReply('Show my balance')">💳 Account balance</button>
            <button class="quick-reply-btn" onclick="sendQuickReply('Recent transactions')">📊 Transaction history</button>
        </div>
    `;
    switchChatTab('current');
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    if (checkAuth()) {
        console.log('User authenticated');
        startNewChat();
    }
});

