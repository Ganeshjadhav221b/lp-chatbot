// LazyPay Login - Integrated with Flask Backend
const API_BASE_URL = window.location.origin;

// Check if already logged in
if (localStorage.getItem('lazypay_auth')) {
    window.location.href = '/lazypay/app';
}

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    // Login Form Handler
    const loginForm = document.getElementById('loginForm');
    if (!loginForm) {
        console.error('Login form not found!');
        return;
    }
    
    loginForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const mobile = document.getElementById('mobile').value;
    const password = document.getElementById('password').value;
    const loginBtn = document.getElementById('loginBtn');
    const errorMessage = document.getElementById('error-message');
    
    // Validate mobile number (10 digits)
    if (!/^[0-9]{10}$/.test(mobile)) {
        showError('Please enter a valid 10-digit mobile number');
        return;
    }
    
    // Show loading
    loginBtn.textContent = 'Logging in...';
    loginBtn.disabled = true;
    errorMessage.textContent = '';
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                mobile: mobile,
                password: password
            })
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            // Save auth token and user info
            localStorage.setItem('lazypay_auth', data.token);
            localStorage.setItem('lazypay_user', JSON.stringify({
                mobile: data.user.mobile,
                name: data.user.full_name || 'User',
                email: data.user.email || '',
                uuid: data.user.uuid
            }));
            
            // Show success message
            showSuccess('Login successful! Redirecting...');
            
            // Redirect to app
            setTimeout(() => {
                window.location.href = '/lazypay/app';
            }, 1000);
        } else {
            showError(data.error || 'Login failed. Please check your credentials.');
            loginBtn.textContent = 'Login';
            loginBtn.disabled = false;
        }
    } catch (error) {
        console.error('Login error:', error);
        showError('Connection error. Please try again.');
        loginBtn.textContent = 'Login';
        loginBtn.disabled = false;
    }
    });
});

function showError(message) {
    const errorDiv = document.getElementById('error-message');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
    errorDiv.style.background = '#fee';
    errorDiv.style.color = '#c33';
    errorDiv.style.padding = '10px';
    errorDiv.style.borderRadius = '8px';
    errorDiv.style.marginTop = '15px';
}

function showSuccess(message) {
    const errorDiv = document.getElementById('error-message');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
    errorDiv.style.background = '#efe';
    errorDiv.style.color = '#3c3';
    errorDiv.style.padding = '10px';
    errorDiv.style.borderRadius = '8px';
    errorDiv.style.marginTop = '15px';
}

// Auto-fill demo credentials (for testing)
document.addEventListener('DOMContentLoaded', function() {
    const demoBtn = document.createElement('button');
    demoBtn.textContent = '🔓 Use Demo Login';
    demoBtn.type = 'button';
    demoBtn.style.cssText = 'width: 100%; padding: 12px; margin-top: 10px; border: 2px dashed #8B1538; background: transparent; color: #8B1538; border-radius: 12px; cursor: pointer; font-size: 14px;';
    demoBtn.onclick = function() {
        document.getElementById('mobile').value = '9999999999';
        document.getElementById('password').value = 'demo123';
    };
    document.querySelector('.login-form').appendChild(demoBtn);
});

