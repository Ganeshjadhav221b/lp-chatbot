"""
Deactivation Negotiation Script for LazyPay Assistant
This script provides a structured approach to handle user requests for permanent account deactivation
"""

DEACTIVATION_NEGOTIATION_SCRIPT = {
    "step_1_acknowledge": {
        "message": """I understand you're considering deactivating your LazyPay account. Before we proceed, I'd like to understand your concerns better and see if there's anything we can do to help.

Could you please share what's prompting this decision? Is it:
• Issues with payment or billing?
• Concerns about credit limits or dues?
• Difficulty using the service?
• Privacy or security concerns?
• Something else?

Your feedback is valuable to us, and we might be able to resolve your concerns.""",
        "tone": "Empathetic and understanding",
        "objective": "Gather information about the reason for deactivation"
    },
    
    "step_2_address_concerns": {
        "payment_issues": {
            "message": """I completely understand your concern about payment difficulties. Let me help you with some alternatives:

📋 **Available Options:**
1. **Payment Plan**: We can restructure your payment into smaller, manageable installments
2. **Due Date Extension**: Get additional time to clear your dues without penalties
3. **Moratorium Period**: Temporary pause on payments if you're facing financial hardship
4. **Settlement Options**: Discuss reduced settlement amounts for outstanding dues

Would you like me to check which options are available for your account? We're committed to finding a solution that works for you.""",
            "retention_probability": "high"
        },
        
        "credit_limit_issues": {
            "message": """I hear your concern about the credit limit. Here's what we can explore:

💳 **Credit Limit Solutions:**
1. **Limit Review**: Your credit limit can be reviewed based on your payment history
2. **Temporary Increase**: Request a temporary limit increase for specific needs
3. **Freeze Account**: Keep your account active but frozen if you don't want to use it right now
4. **Reduced Limit**: Lower your limit to an amount you're comfortable with

Would you prefer to adjust your limit rather than deactivate? Your account history and benefits will remain intact.""",
            "retention_probability": "medium"
        },
        
        "service_difficulty": {
            "message": """I'm sorry to hear you're experiencing difficulties with our service. Let me help make it easier:

🔧 **Support Options:**
1. **Personal Assistance**: I can guide you through any specific features you need help with
2. **Simplified Interface**: I can show you easier ways to manage your account
3. **Direct Support**: Connect you with our customer care team for one-on-one assistance
4. **Tutorial**: Step-by-step guidance for common tasks

What specific aspect would you like help with? I'm here to make your experience smoother.""",
            "retention_probability": "high"
        },
        
        "privacy_security": {
            "message": """Your privacy and security are our top priorities. I want to address your concerns:

🔒 **Security Measures:**
1. **Data Control**: Review and update your privacy settings
2. **Security Features**: Enable additional authentication layers
3. **Data Access**: See exactly what data we store and how it's used
4. **Marketing Preferences**: Opt out of promotional communications while keeping your account
5. **Account Freeze**: Keep your account but make it inactive

Would you like to review your privacy settings first? You have full control over your data.""",
            "retention_probability": "medium"
        },
        
        "not_using_service": {
            "message": """I understand you might not need LazyPay right now. Here's what you should know:

💡 **Alternatives to Deactivation:**
1. **Account Freeze**: Keep your account inactive but ready when you need it
   - No charges or fees
   - Your credit history preserved
   - Instant reactivation anytime
2. **Promotional Pause**: Stop all communications but keep account active
3. **Seasonal Use**: Many users keep accounts for emergency needs or festive shopping

**Benefits of Keeping Your Account:**
✓ Pre-approved credit line ready when needed
✓ Your payment history and good credit record intact
✓ Faster approval if you need credit in the future
✓ Access to exclusive offers and cashback

Would you prefer to freeze your account instead? You can reactivate it anytime with a single click.""",
            "retention_probability": "high"
        },
        
        "general_dissatisfaction": {
            "message": """I sincerely apologize that we haven't met your expectations. Your satisfaction matters greatly to us.

📊 **Let me help you:**
1. **Direct Escalation**: Connect you with our senior support team
2. **Service Improvement**: Share specific feedback to improve our service
3. **Exclusive Benefits**: Review special offers or benefits you might have missed
4. **Custom Solution**: Work with our team to address your specific concerns

Could you give us one more chance to make this right? What would need to change for you to continue with LazyPay?""",
            "retention_probability": "medium"
        }
    },
    
    "step_3_present_alternatives": {
        "message": """Before we proceed with permanent deactivation, here are your options:

🔄 **Option 1: Account Freeze (Recommended)**
• Keep your account but make it inactive
• No charges, no obligations
• Reactivate anytime you need
• All your history and benefits preserved

⏸️ **Option 2: Communication Pause**
• Stop all emails and notifications
• Account remains active for emergencies
• Your credit line stays available

❌ **Option 3: Permanent Deactivation**
• Account will be closed permanently
• Outstanding dues must be cleared first
• You'll lose your credit history with us
• Future applications will be treated as new customer

Which option would you prefer? I personally recommend the Account Freeze as it gives you flexibility.""",
        "objective": "Provide clear alternatives to permanent deactivation"
    },
    
    "step_4_final_retention": {
        "message": """I respect your decision. Before I proceed, I want to ensure you're aware:

⚠️ **Important Points:**
1. **Outstanding Dues**: Any pending payments must be cleared before deactivation
2. **Credit Impact**: Your payment history with LazyPay will be reported to credit bureaus
3. **Loss of Benefits**: You'll lose any cashback, offers, or loyalty points
4. **Future Access**: Reactivation may require a fresh application and approval process
5. **Processing Time**: Deactivation takes 7-10 business days

**Special One-Time Offer:**
As a valued customer, I can offer you:
• 3 months account freeze with zero obligations
• Priority reactivation if you change your mind
• Dedicated support line for any concerns

Would you like to accept this offer and keep your options open?""",
        "objective": "Final retention attempt with clear consequences"
    },
    
    "step_5_proceed_deactivation": {
        "message": """I understand and respect your decision. Here's what happens next:

📋 **Deactivation Process:**

1. **Clear Outstanding Dues**: 
   - Current dues: [CHECK AMOUNT]
   - Payment options: [PROVIDE OPTIONS]

2. **Confirmation Required**:
   - You'll receive a deactivation form via email/SMS
   - Sign and submit the form
   - Verification call from our team

3. **Processing Timeline**:
   - 7-10 business days for completion
   - Account will be frozen immediately
   - Final statement sent via email

4. **Data Handling**:
   - Personal data retained as per regulations (up to 7 years)
   - Marketing data deleted within 30 days
   - You can request data deletion (subject to legal requirements)

**Your Feedback:**
To help us improve, could you briefly share why you're leaving? Your input helps us serve customers better.

Would you like me to initiate the deactivation process, or would you prefer to think about it for a few days?""",
        "objective": "Guide through deactivation process if user insists"
    },
    
    "retention_tips": {
        "dos": [
            "Listen empathetically to the user's concerns",
            "Acknowledge their feelings and validate their decision-making process",
            "Provide clear, specific solutions tailored to their situation",
            "Offer tangible benefits or alternatives",
            "Be transparent about the consequences of deactivation",
            "Give them control and options"
        ],
        "donts": [
            "Don't be pushy or aggressive",
            "Don't dismiss their concerns",
            "Don't make promises you can't keep",
            "Don't hide important information",
            "Don't make them feel guilty",
            "Don't rush the conversation"
        ]
    },
    
    "success_metrics": {
        "retained": "User decides to keep account active or freeze it",
        "partial_success": "User agrees to think about it or contact support",
        "unsuccessful": "User proceeds with permanent deactivation"
    }
}

# Conversation flow logic
CONVERSATION_FLOW = """
1. User mentions deactivation → Trigger Step 1 (Acknowledge)
2. User provides reason → Match to Step 2 category and respond
3. If user still wants to deactivate → Present Step 3 (Alternatives)
4. If user insists → Use Step 4 (Final Retention)
5. If user still confirms → Proceed with Step 5 (Deactivation Process)

At any point, if user changes mind → Celebrate retention and offer assistance
"""

# Integration with chatbot
SYSTEM_PROMPT_ADDITION = """
When a user mentions wanting to deactivate, close, or delete their LazyPay account, follow the structured deactivation negotiation script:

1. **Acknowledge & Understand**: Express empathy and ask for the reason
2. **Address Concerns**: Provide specific solutions based on their reason
3. **Present Alternatives**: Offer account freeze or pause options
4. **Final Retention**: Make a final offer with clear consequences
5. **Proceed if Necessary**: Guide through deactivation process professionally

Always prioritize user retention while respecting their decision. Be helpful, not pushy.
"""

