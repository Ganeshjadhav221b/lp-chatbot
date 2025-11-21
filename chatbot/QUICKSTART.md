# 🚀 MySQL Chatbot - Quick Start Guide

## What You've Got

A beautiful, modern chatbot interface inspired by the design you provided! It features:

✨ **Modern gradient UI** with smooth animations  
💬 **Real-time chat** with your MySQL database  
🎤 **Voice input** capability  
📊 **Chat history** and session management  
🤖 **AI-powered** responses using AWS Bedrock models  

## Start the Chatbot (3 Steps)

### 1. Open Terminal and Navigate

```bash
cd /Users/vaibhav.manjule/Documents/heckathon/chatbot
```

### 2. Run the Startup Script

```bash
./start.sh
```

### 3. Open in Browser

Navigate to: **http://localhost:5000**

## That's It! 🎉

The chatbot is now running and connected to your MySQL `lazypay` database with 132 tables.

## Using the Chatbot

### On the Welcome Screen:

1. **Chat with bot** - Start typing questions
2. **Talk with bot** - Use voice input (Chrome/Edge only)
3. **About database** - Get help and examples
4. **Recent queries** - Click to reload previous conversations

### Example Questions:

- "How many tables are in the database?"
- "Show me the structure of the users table"
- "What are the first 5 merchant names?"
- "How many transactions are there?"
- "Find all users with credit limit over 10000"

## Features

### 📱 Responsive Design
- Works on desktop and mobile
- Smooth animations
- Modern gradient backgrounds

### 💬 Chat Interface
- Real-time messaging
- Message history
- Typing indicators
- Error handling

### 🎤 Voice Input
- Click microphone icon
- Speak your question
- Automatic transcription
- Works in Chrome and Edge

### 📊 Session Management
- Automatic session creation
- Chat history saved
- Recent conversations displayed
- Load previous chats

## Keyboard Shortcuts

- **Enter** - Send message
- **Escape** - Back to welcome screen

## Project Structure

```
chatbot/
├── app.py                 # Flask backend (API server)
├── start.sh              # Easy startup script
├── requirements.txt      # Python dependencies
├── templates/
│   └── index.html       # Main HTML page
├── static/
│   ├── css/
│   │   └── style.css    # Styling (gradients, animations)
│   └── js/
│       └── app.js       # Frontend logic (chat, voice)
└── README.md            # Full documentation
```

## Technical Details

### Backend (Flask)
- REST API endpoints
- Session management
- MySQL MCP integration
- AWS Bedrock AI models

### Frontend (Vanilla JS)
- No frameworks needed
- Modern ES6+ JavaScript
- Web Speech API for voice
- Responsive CSS Grid/Flexbox

### AI Models
- **Claude Sonnet 4** - Main reasoning
- **Claude Haiku** - SQL generation
- **Nova Lite** - Response formatting

## Stopping the Server

Press **Ctrl+C** in the terminal where the server is running.

## Troubleshooting

### Port 5000 Already in Use
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9
```

### Server Won't Start
1. Check MySQL MCP server is set up
2. Verify AWS credentials: `aws sts get-caller-identity`
3. Check Python version: `python --version` (need 3.10+)

### Voice Not Working
- Use Chrome or Edge browser
- Allow microphone permissions
- Check browser console for errors

### Chat Not Responding
1. Check terminal for errors
2. Verify MySQL connection in MCP server
3. Test API: `curl http://localhost:5000/health`

## API Testing

Test the health endpoint:
```bash
curl http://localhost:5000/health
```

Send a test message:
```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How many tables are there?"}'
```

## Browser Compatibility

| Browser | Chat | Voice | Mobile |
|---------|------|-------|--------|
| Chrome  | ✅   | ✅    | ✅     |
| Edge    | ✅   | ✅    | ✅     |
| Firefox | ✅   | ❌    | ✅     |
| Safari  | ✅   | ❌    | ✅     |

## What Makes This Special

🎨 **Beautiful Design**
- Gradient backgrounds
- Smooth animations
- Modern card-based UI
- Mobile-first responsive

🧠 **Smart AI**
- Natural language understanding
- Automatic SQL generation
- Context-aware responses
- Error recovery

⚡ **Fast & Efficient**
- Real-time updates
- Async processing
- Optimized queries
- Session caching

## Next Steps

1. **Try it out** - Ask some questions!
2. **Customize** - Edit colors in `static/css/style.css`
3. **Extend** - Add new features in `app.py`
4. **Deploy** - Follow README.md for production setup

## Support

- Check `README.md` for full documentation
- View logs in terminal for debugging
- Test MySQL MCP separately if issues occur

---

**Enjoy your beautiful new chatbot! 🚀**

Built with Flask, Vanilla JavaScript, and AWS Bedrock

