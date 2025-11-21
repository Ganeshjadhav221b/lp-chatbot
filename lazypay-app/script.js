// Authentication Check
function checkAuth() {
    const authToken = localStorage.getItem('lazypay_auth');
    if (!authToken) {
        window.location.href = 'login.html';
        return false;
    }
    
    // Load user info
    const userInfo = JSON.parse(localStorage.getItem('lazypay_user') || '{}');
    console.log('Logged in as:', userInfo.name);
    
    return true;
}

// Logout Function
function logout() {
    localStorage.removeItem('lazypay_auth');
    localStorage.removeItem('lazypay_user');
    window.location.href = 'login.html';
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
        
        // Load chat history when opening
        loadChatHistory();
        
        // Focus on input
        setTimeout(() => {
            document.getElementById('chatInput').focus();
        }, 300);
    } else {
        chatWidget.classList.remove('active');
        if (chatFloatWrapper) {
            chatFloatWrapper.style.display = 'block';
        }
        
        // Save current chat if there are messages
        if (currentMessages.length > 0) {
            saveChatSession();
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

function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Create new chat session if needed
    if (!currentChatId) {
        currentChatId = Date.now().toString();
        currentMessages = [];
    }
    
    // Add user message
    addMessage(message, 'user');
    
    // Save to current session
    currentMessages.push({
        text: message,
        type: 'user',
        timestamp: new Date().toISOString()
    });
    
    // Clear input
    input.value = '';
    
    // Show typing indicator
    showTypingIndicator();
    
    // Simulate bot response
    setTimeout(() => {
        hideTypingIndicator();
        const response = getBotResponse(message);
        addMessage(response, 'bot');
        
        // Save bot response
        currentMessages.push({
            text: response,
            type: 'bot',
            timestamp: new Date().toISOString()
        });
    }, 1500);
}

function sendQuickReply(message) {
    addMessage(message, 'user');
    
    // Remove quick replies
    const quickReplies = document.querySelector('.quick-replies');
    if (quickReplies) {
        quickReplies.style.display = 'none';
    }
    
    // Show typing indicator
    showTypingIndicator();
    
    // Simulate bot response
    setTimeout(() => {
        hideTypingIndicator();
        const response = getBotResponse(message);
        addMessage(response, 'bot');
    }, 1500);
}

function addMessage(text, type) {
    const messagesContainer = document.getElementById('chatMessages');
    const time = new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    
    const avatar = type === 'bot' 
        ? '<div class="message-avatar"><img src="assets/chat%20bot.png" alt="Bot" class="bot-avatar-img"></div>'
        : '<div class="message-avatar"><i class="fas fa-user"></i></div>';
    
    messageDiv.innerHTML = `
        ${avatar}
        <div class="message-content">
            <div class="message-text">${text}</div>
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
        <div class="message-avatar"><img src="assets/chat%20bot.png" alt="Bot" class="bot-avatar-img"></div>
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

function getBotResponse(message) {
    const lowerMsg = message.toLowerCase();
    
    // Pattern matching for responses
    if (lowerMsg.includes('dues') || lowerMsg.includes('payment')) {
        return "Great news! ✅ You have no pending dues. Your last payment of ₹2,500 was received on Nov 15, 2024. Keep up the good work! 🎉";
    }
    else if (lowerMsg.includes('balance') || lowerMsg.includes('account')) {
        return "Your current LazyPay balance:\n💳 Available Credit: ₹50,000\n📊 Used Credit: ₹0\n✨ Total Limit: ₹50,000\n\nYou're all set for shopping! 🛍️";
    }
    else if (lowerMsg.includes('transaction') || lowerMsg.includes('history')) {
        return "Here are your recent transactions:\n\n📅 Nov 15, 2024 - Paylater Payment: ₹2,500\n📅 Oct 28, 2024 - XpressLoan EMI: ₹5,000\n📅 Oct 10, 2024 - Shopping: ₹3,200\n\nNeed more details? Visit the Dues section! 📊";
    }
    else if (lowerMsg.includes('kyc')) {
        return "Your KYC status: ✅ Verified\n\n🎉 Congratulations! Your account is fully verified. You can now:\n• Use EMI options\n• Get higher credit limits\n• Access XpressLoan\n\nEnjoy all the benefits! 💪";
    }
    else if (lowerMsg.includes('loan') || lowerMsg.includes('xpress')) {
        return "XpressLoan Info:\n\n💰 Available Amount: ₹3,80,000\n⚡ Instant disbursement\n✅ Directly to your bank\n📊 Flexible EMI options\n\nWant to withdraw? Just tap the 'Withdraw now' button on the home screen! 🚀";
    }
    else if (lowerMsg.includes('help') || lowerMsg.includes('support')) {
        return "I'm here to help! 😊\n\n📞 Support: 1800-XXX-XXXX\n📧 Email: support@lazypay.com\n💬 Chat: Available 24/7\n\nWhat would you like to know more about?";
    }
    else if (lowerMsg.includes('hi') || lowerMsg.includes('hello') || lowerMsg.includes('hey')) {
        return "Hello! 👋 Welcome to LazyPay Assistant. I can help you with:\n\n• Account balance\n• Dues and payments\n• Transaction history\n• KYC status\n• XpressLoan info\n\nHow can I assist you today? 😊";
    }
    else if (lowerMsg.includes('thank')) {
        return "You're welcome! 😊 Happy to help! If you need anything else, just ask. Have a great day! 🌟";
    }
    else {
        return "I understand you're asking about: \"" + message + "\"\n\nI can help you with:\n• 💰 Check dues\n• 💳 Account balance\n• 📊 Transaction history\n• ✅ KYC status\n• ⚡ XpressLoan info\n\nPlease select from the options above or ask me anything! 😊";
    }
}

function handleChatKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

// Chat History Functions
function saveChatSession() {
    if (!currentChatId || currentMessages.length === 0) return;
    
    const sessions = JSON.parse(localStorage.getItem('lazypay_chat_history') || '[]');
    
    // Get first user message as title
    const firstUserMessage = currentMessages.find(m => m.type === 'user');
    const title = firstUserMessage ? firstUserMessage.text : 'Untitled Chat';
    
    const session = {
        id: currentChatId,
        title: title.substring(0, 50),
        messages: currentMessages,
        timestamp: new Date().toISOString(),
        messageCount: currentMessages.length
    };
    
    // Add or update session
    const existingIndex = sessions.findIndex(s => s.id === currentChatId);
    if (existingIndex >= 0) {
        sessions[existingIndex] = session;
    } else {
        sessions.unshift(session); // Add to beginning
    }
    
    // Keep only last 20 sessions
    if (sessions.length > 20) {
        sessions.pop();
    }
    
    localStorage.setItem('lazypay_chat_history', JSON.stringify(sessions));
}

function loadChatHistory() {
    const sessions = JSON.parse(localStorage.getItem('lazypay_chat_history') || '[]');
    const historyList = document.getElementById('historyList');
    
    if (sessions.length === 0) {
        historyList.innerHTML = `
            <div class="empty-history">
                <i class="fas fa-inbox"></i>
                <p>No past conversations yet</p>
                <small>Your chat history will appear here</small>
            </div>
        `;
        return;
    }
    
    historyList.innerHTML = sessions.map(session => {
        const date = new Date(session.timestamp);
        const timeAgo = getTimeAgo(date);
        const preview = session.messages.slice(0, 2).map(m => 
            `${m.type === 'user' ? 'You' : 'Bot'}: ${m.text.substring(0, 40)}...`
        ).join(' ');
        
        return `
            <div class="history-item" onclick="restoreChatSession('${session.id}')">
                <div class="history-item-header">
                    <div class="history-item-title">${escapeHtml(session.title)}</div>
                    <div class="history-item-time">${timeAgo}</div>
                </div>
                <div class="history-item-preview">${escapeHtml(preview)}</div>
                <div class="history-item-count">
                    <i class="fas fa-comment-dots"></i>
                    ${session.messageCount} messages
                </div>
            </div>
        `;
    }).join('');
}

function restoreChatSession(sessionId) {
    const sessions = JSON.parse(localStorage.getItem('lazypay_chat_history') || '[]');
    const session = sessions.find(s => s.id === sessionId);
    
    if (!session) return;
    
    // Clear current chat
    const messagesContainer = document.getElementById('chatMessages');
    messagesContainer.innerHTML = '';
    
    // Set current session
    currentChatId = sessionId;
    currentMessages = [...session.messages];
    
    // Restore messages
    session.messages.forEach(msg => {
        const time = new Date(msg.timestamp).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${msg.type}-message`;
        
        const avatar = msg.type === 'bot' 
            ? '<div class="message-avatar"><img src="assets/chat%20bot.png" alt="Bot" class="bot-avatar-img"></div>'
            : '<div class="message-avatar"><i class="fas fa-user"></i></div>';
        
        messageDiv.innerHTML = `
            ${avatar}
            <div class="message-content">
                <div class="message-text">${escapeHtml(msg.text)}</div>
                <div class="message-time">${time}</div>
            </div>
        `;
        
        messagesContainer.appendChild(messageDiv);
    });
    
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    
    // Switch to current chat tab
    switchChatTab('current');
    
    showToast('Chat session restored! Continue your conversation.');
}

function getTimeAgo(date) {
    const seconds = Math.floor((new Date() - date) / 1000);
    
    if (seconds < 60) return 'Just now';
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
    if (seconds < 604800) return `${Math.floor(seconds / 86400)}d ago`;
    
    return date.toLocaleDateString();
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Start new chat
function startNewChat() {
    currentChatId = null;
    currentMessages = [];
    const messagesContainer = document.getElementById('chatMessages');
    messagesContainer.innerHTML = `
        <div class="message bot-message">
            <div class="message-avatar">
                <img src="assets/chat%20bot.png" alt="Bot" class="bot-avatar-img">
            </div>
            <div class="message-content">
                <div class="message-text">
                    Hi! 👋 I'm your LazyPay Assistant. How can I help you today?
                </div>
                <div class="message-time">Just now</div>
            </div>
        </div>
        
        <div class="quick-replies">
            <button class="quick-reply-btn" onclick="sendQuickReply('Check my dues')">
                💰 Check my dues
            </button>
            <button class="quick-reply-btn" onclick="sendQuickReply('Account balance')">
                💳 Account balance
            </button>
            <button class="quick-reply-btn" onclick="sendQuickReply('Transaction history')">
                📊 Transaction history
            </button>
            <button class="quick-reply-btn" onclick="sendQuickReply('KYC status')">
                ✅ KYC status
            </button>
        </div>
    `;
    switchChatTab('current');
    showToast('New chat started!');
}

// Page Navigation
function showPage(pageName) {
    // Hide all pages
    const pages = document.querySelectorAll('.page');
    pages.forEach(page => {
        page.classList.remove('active');
    });

    // Remove active state from all nav buttons
    const navBtns = document.querySelectorAll('.nav-btn');
    navBtns.forEach(btn => {
        btn.classList.remove('active');
    });

    // Show selected page
    const pageMap = {
        'home': 'homePage',
        'dues': 'duesPage',
        'profile': 'profilePage',
        'help': 'helpPage'
    };

    const targetPageId = pageMap[pageName];
    const targetPage = document.getElementById(targetPageId);
    
    if (targetPage) {
        targetPage.classList.add('active');
        
        // Scroll to top
        window.scrollTo({ top: 0, behavior: 'smooth' });
        
        // Update active nav button (except for help which is in header)
        if (pageName !== 'help') {
            const activeBtn = Array.from(navBtns).find(btn => 
                btn.getAttribute('onclick').includes(pageName)
            );
            if (activeBtn) {
                activeBtn.classList.add('active');
            }
        }
    }
}

// Add smooth scroll behavior
document.addEventListener('DOMContentLoaded', function() {
    // Check authentication
    checkAuth();
    

    // Add click animations to cards
    const cards = document.querySelectorAll('.service-card, .help-card');
    cards.forEach(card => {
        card.addEventListener('click', function() {
            this.style.transform = 'scale(0.95)';
            setTimeout(() => {
                this.style.transform = '';
            }, 150);
        });
    });

    // Add click feedback to buttons
    const buttons = document.querySelectorAll('.action-btn, .withdraw-btn');
    buttons.forEach(button => {
        button.addEventListener('click', function(e) {
            // Create ripple effect
            const ripple = document.createElement('span');
            ripple.style.position = 'absolute';
            ripple.style.borderRadius = '50%';
            ripple.style.background = 'rgba(255, 255, 255, 0.5)';
            ripple.style.width = '20px';
            ripple.style.height = '20px';
            ripple.style.pointerEvents = 'none';
            
            const rect = this.getBoundingClientRect();
            ripple.style.left = (e.clientX - rect.left - 10) + 'px';
            ripple.style.top = (e.clientY - rect.top - 10) + 'px';
            
            this.appendChild(ripple);
            
            setTimeout(() => {
                ripple.remove();
            }, 600);
            
            // Show toast notification
            showToast('Feature coming soon!');
        });
    });

    // Menu items click handler
    const menuItems = document.querySelectorAll('.menu-item');
    menuItems.forEach(item => {
        item.addEventListener('click', function() {
            const text = this.querySelector('span').textContent;
            if (text === 'Logout') {
                showToast('Logging out...');
                setTimeout(() => {
                    logout();
                }, 1000);
            } else {
                showToast(`${text} - Coming soon!`);
            }
        });
    });

    console.log('LazyPay App initialized! 🚀');
});

// Toast notification
function showToast(message) {
    // Remove existing toast if any
    const existingToast = document.querySelector('.toast');
    if (existingToast) {
        existingToast.remove();
    }

    // Create toast
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.textContent = message;
    toast.style.cssText = `
        position: fixed;
        bottom: 100px;
        left: 50%;
        transform: translateX(-50%);
        background: rgba(0, 0, 0, 0.8);
        color: white;
        padding: 12px 24px;
        border-radius: 25px;
        font-size: 14px;
        z-index: 1000;
        animation: slideUp 0.3s ease;
        max-width: 80%;
        text-align: center;
    `;

    document.body.appendChild(toast);

    // Remove after 3 seconds
    setTimeout(() => {
        toast.style.animation = 'slideDown 0.3s ease';
        setTimeout(() => {
            toast.remove();
        }, 300);
    }, 3000);
}

// Add animations CSS
const style = document.createElement('style');
style.textContent = `
    @keyframes slideUp {
        from {
            transform: translateX(-50%) translateY(20px);
            opacity: 0;
        }
        to {
            transform: translateX(-50%) translateY(0);
            opacity: 1;
        }
    }

    @keyframes slideDown {
        from {
            transform: translateX(-50%) translateY(0);
            opacity: 1;
        }
        to {
            transform: translateX(-50%) translateY(20px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

