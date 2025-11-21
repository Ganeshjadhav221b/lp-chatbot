-- Add user with mobile 9876543210

-- First, add to users table
INSERT INTO users (
    uuid, mobile, email, userId, isBlocked, isEmailVerified, 
    isMbVerified, optedOut, riskScore, sourceCode, 
    creditLimit, balance, maxTxnLimit, active
) VALUES (
    127720475, 
    '9876543210', 
    'user@lazypay.com', 
    'LP9876543210',
    0, 1, 1, 0, 0, 1,
    50000.00, 0.00, 10000.00, 1
) ON DUPLICATE KEY UPDATE uuid=uuid;

-- Add to auth_users table with password 'demo123'
-- Password hash for 'demo123'
INSERT INTO auth_users (
    mobile, username, email, full_name, password_hash, created_at
) VALUES (
    '9876543210',
    'user9876',
    'user@lazypay.com',
    'LazyPay User',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYILCdWFpBm',
    CURRENT_TIMESTAMP
) ON DUPLICATE KEY UPDATE mobile=mobile;

-- Verify the users were added
SELECT 'Users added successfully!' as status;
SELECT uuid, mobile, email FROM users WHERE mobile = '9876543210';
SELECT id, mobile, username, email FROM auth_users WHERE mobile = '9876543210';

