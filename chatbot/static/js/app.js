// LazyPay Assistant - Frontend JavaScript
let sessionId = null;
let currentMode = 'chat'; // 'chat' or 'voice'
let authToken = null;

// DOM Elements
const welcomeScreen = document.getElementById('welcomeScreen');
const chatScreen = document.getElementById('chatScreen');
const messagesContainer = document.getElementById('messagesContainer');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const voiceBtn = document.getElementById('voiceBtn');
const loadingIndicator = document.getElementById('loadingIndicator');
const newChatBtn = document.getElementById('newChatBtn');

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    // Check authentication
    authToken = localStorage.getItem('token');
    if (!authToken) {
        window.location.href = '/login';
        return;
    }
    
    // Verify token
    verifyAuth();
    setupEventListeners();
});

// Verify authentication
async function verifyAuth() {
    try {
        const response = await fetch('/api/verify', {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${authToken}`
            },
            credentials: 'include'
        });
        
        if (!response.ok) {
            // Token invalid, redirect to login
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            window.location.href = '/login';
        }
    } catch (error) {
        console.error('Auth verification error:', error);
    }
}

// Logout function
function logout() {
    fetch('/api/logout', {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${authToken}`
        },
        credentials: 'include'
    }).then(() => {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        window.location.href = '/login';
    });
}

function setupEventListeners() {
    // Send message on button click
    sendBtn.addEventListener('click', sendMessage);
    
    // Send message on Enter key
    messageInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    // Voice input
    voiceBtn.addEventListener('click', startVoiceInput);
}

// Start chat with specified mode
function startChat(mode) {
    currentMode = mode;
    createNewSession();
    showChatScreen();
    
    if (mode === 'voice') {
        setTimeout(startVoiceInput, 500);
    }
}

// Create new session
function createNewSession() {
    fetch('/api/new-session', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        sessionId = data.session_id;
        messagesContainer.innerHTML = '';
        addBotMessage("Hello! I'm LazyPay Assistant. Ask me anything about your LazyPay data!");
    })
    .catch(error => {
        console.error('Error creating session:', error);
        showError('Failed to create session');
    });
}

// Start new chat
function startNewChat() {
    createNewSession();
    showChatScreen();
}

// Send message
async function sendMessage() {
    const message = messageInput.value.trim();
    
    if (!message) return;
    
    if (!sessionId) {
        await createNewSession();
    }
    
    // Add user message to UI
    addUserMessage(message);
    messageInput.value = '';
    
    // Show loading
    showLoading(true);
    disableInput(true);
    
    // Send to backend
    fetch('/api/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${authToken}`
        },
        credentials: 'include',
        body: JSON.stringify({
            message: message,
            session_id: sessionId
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            throw new Error(data.error);
        }
        
        addBotMessage(data.response);
        sessionId = data.session_id;
    })
    .catch(error => {
        console.error('Error:', error);
        addBotMessage("Sorry, I encountered an error processing your request. Please try again.");
    })
    .finally(() => {
        showLoading(false);
        disableInput(false);
        messageInput.focus();
    });
}

// Add user message to UI
function addUserMessage(text) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message user';
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-user"></i>
        </div>
        <div class="message-bubble">
            <div class="message-content">${escapeHtml(text)}</div>
            <div class="message-time">${formatTime(new Date())}</div>
        </div>
    `;
    messagesContainer.appendChild(messageDiv);
    scrollToBottom();
}

// Add bot message to UI
function addBotMessage(text) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot';
    
    // Format text with markdown-like syntax
    const formattedText = formatBotMessage(text);
    
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <img src="/static/images/chatbot.png" alt="LazyPay Bot" class="bot-avatar-img">
        </div>
        <div class="message-bubble">
            <div class="message-content">${formattedText}</div>
            <div class="message-time">${formatTime(new Date())}</div>
        </div>
    `;
    messagesContainer.appendChild(messageDiv);
    scrollToBottom();
}

// Format bot message with basic markdown
function formatBotMessage(text) {
    // Escape HTML first
    text = escapeHtml(text);
    
    // Convert pipe-separated tables to HTML tables
    text = convertTablesToHTML(text);
    
    // Bold text **text**
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Lists with -
    text = text.replace(/^- (.+)$/gm, '• $1');
    
    // Numbered lists
    text = text.replace(/^(\d+)\. (.+)$/gm, '<strong>$1.</strong> $2');
    
    // Line breaks
    text = text.replace(/\n/g, '<br>');
    
    return text;
}

// Convert pipe-separated tables to HTML
function convertTablesToHTML(text) {
    const lines = text.split('\n');
    let result = [];
    let inTable = false;
    let tableRows = [];
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        
        // Check if this is a table row (starts and ends with |)
        if (line.startsWith('|') && line.endsWith('|')) {
            // Skip separator lines (contains only |, -, and spaces)
            if (/^[\|\-\s]+$/.test(line)) {
                continue;
            }
            
            inTable = true;
            const cells = line.split('|')
                .map(cell => cell.trim())
                .filter(cell => cell.length > 0);
            
            tableRows.push(cells);
        } else {
            // End of table or regular line
            if (inTable && tableRows.length > 0) {
                result.push(buildHTMLTable(tableRows));
                tableRows = [];
                inTable = false;
            }
            result.push(line);
        }
    }
    
    // Handle table at end of text
    if (tableRows.length > 0) {
        result.push(buildHTMLTable(tableRows));
    }
    
    return result.join('\n');
}

// Build HTML table from rows
function buildHTMLTable(rows) {
    if (rows.length === 0) return '';
    
    let html = '<table>';
    
    // First row is header
    html += '<thead><tr>';
    rows[0].forEach(cell => {
        html += `<th>${cell}</th>`;
    });
    html += '</tr></thead>';
    
    // Rest are data rows
    if (rows.length > 1) {
        html += '<tbody>';
        for (let i = 1; i < rows.length; i++) {
            html += '<tr>';
            rows[i].forEach((cell, idx) => {
                // Add status classes for SUCCESS/FAILED
                let cellClass = '';
                if (cell.includes('SUCCESS') || cell.includes('✅')) {
                    cellClass = ' class="status-success"';
                } else if (cell.includes('FAILED') || cell.includes('❌')) {
                    cellClass = ' class="status-failed"';
                } else if (cell.includes('PENDING') || cell.includes('⏳')) {
                    cellClass = ' class="status-pending"';
                }
                html += `<td${cellClass}>${cell}</td>`;
            });
            html += '</tr>';
        }
        html += '</tbody>';
    }
    
    html += '</table>';
    return html;
}

// Show info about database
function showInfo() {
    createNewSession();
    showChatScreen();
    setTimeout(() => {
        addBotMessage("I can help you query your MySQL database using natural language! Here are some things you can ask:\n\n• How many tables are in the database?\n• Show me the structure of a table\n• Get data from specific tables\n• Count records\n• Find specific information\n\nJust ask your question in plain English!");
    }, 500);
}

// Load recent sessions
function loadRecentSessions() {
    fetch('/api/sessions')
        .then(response => response.json())
        .then(data => {
            displayRecentSessions(data.sessions);
        })
        .catch(error => {
            console.error('Error loading sessions:', error);
        });
}

// Display recent sessions
function displayRecentSessions(sessions) {
    if (!sessions || sessions.length === 0) {
        recentList.innerHTML = '<p style="color: #999; text-align: center; padding: 20px;">No recent queries yet</p>';
        return;
    }
    
    recentList.innerHTML = sessions.slice(0, 3).map((session, index) => {
        const iconType = index % 2 === 0 ? 'chat' : 'voice';
        const icon = iconType === 'chat' ? 'fa-comment' : 'fa-microphone';
        
        return `
            <div class="recent-item" onclick="loadSession('${session.session_id}')">
                <div class="recent-icon ${iconType}">
                    <i class="fas ${icon}"></i>
                </div>
                <div class="recent-text">${escapeHtml(session.preview)}</div>
            </div>
        `;
    }).join('');
}

// Load a previous session
function loadSession(sid) {
    fetch(`/api/history/${sid}`)
        .then(response => response.json())
        .then(data => {
            sessionId = data.session_id;
            showChatScreen();
            messagesContainer.innerHTML = '';
            
            // Display all messages from history
            data.messages.forEach(msg => {
                if (msg.role === 'user') {
                    addUserMessage(msg.content);
                } else {
                    addBotMessage(msg.content);
                }
            });
        })
        .catch(error => {
            console.error('Error loading session:', error);
            showError('Failed to load chat history');
        });
}

// Voice input (uses Web Speech API)
function startVoiceInput() {
    if (!('webkitSpeechRecognition' in window)) {
        alert('Voice input is not supported in your browser. Please use Chrome or Edge.');
        return;
    }
    
    const recognition = new webkitSpeechRecognition();
    recognition.lang = 'en-US';
    recognition.continuous = false;
    recognition.interimResults = false;
    
    voiceBtn.innerHTML = '<i class="fas fa-circle" style="color: red;"></i>';
    voiceBtn.style.animation = 'pulse 1s infinite';
    
    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        messageInput.value = transcript;
        sendMessage();
    };
    
    recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
        voiceBtn.style.animation = '';
    };
    
    recognition.onend = () => {
        voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
        voiceBtn.style.animation = '';
    };
    
    recognition.start();
}

// UI Helper Functions
function showWelcomeScreen() {
    welcomeScreen.style.display = 'flex';
    chatScreen.style.display = 'none';
    newChatBtn.style.display = 'none';
    messagesContainer.innerHTML = '';
    sessionId = null;
}

function showChatScreen() {
    welcomeScreen.style.display = 'none';
    chatScreen.style.display = 'flex';
    newChatBtn.style.display = 'flex';
    messageInput.focus();
}

function showLoading(show) {
    if (show) {
        loadingIndicator.classList.add('show');
    } else {
        loadingIndicator.classList.remove('show');
    }
}

function disableInput(disable) {
    messageInput.disabled = disable;
    sendBtn.disabled = disable;
}

function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function showError(message) {
    addBotMessage(`Error: ${message}`);
}

// Utility Functions
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatTime(date) {
    return date.toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Add pulse animation for voice button
const style = document.createElement('style');
style.textContent = `
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.1); }
    }
`;
document.head.appendChild(style);

// Handle window focus
window.addEventListener('focus', () => {
    if (chatScreen.style.display !== 'none') {
        messageInput.focus();
    }
});

