# MySQL Chatbot Service

A beautiful, modern web-based chatbot interface for querying your MySQL database using natural language powered by AWS Bedrock AI models.

## Features

- 🎨 **Modern UI** - Beautiful gradient design inspired by modern mobile apps
- 💬 **Natural Language** - Ask questions in plain English
- 🎤 **Voice Input** - Talk to your database (Chrome/Edge only)
- 📊 **Smart Queries** - Automatic SQL generation and execution
- 💾 **Chat History** - Recent conversations saved
- 🤖 **Multi-Model AI** - Claude Sonnet 4, Claude Haiku, Amazon Nova Lite

## Prerequisites

- Python 3.10+
- MySQL MCP Server (already set up)
- AWS Bedrock access
- Modern web browser

## Quick Start

### 1. Install Dependencies

```bash
cd /Users/vaibhav.manjule/Documents/heckathon/chatbot
pip install -r requirements.txt
```

### 2. Start the Server

```bash
python app.py
```

### 3. Open in Browser

Navigate to: **http://localhost:5000**

## Usage

### Chat Mode
1. Click "Chat with bot" or "Start new chat"
2. Type your question about the database
3. Get instant AI-powered responses

### Voice Mode
1. Click "Talk with bot"
2. Click the microphone icon
3. Speak your question
4. Get voice-to-text query and response

### Example Questions

- "How many tables are in the database?"
- "Show me the structure of the users table"
- "What are the first 5 merchant names?"
- "How many transactions are there?"
- "Find users with credit limit over 10000"

## Architecture

```
┌─────────────┐
│   Browser   │
│  (React UI) │
└──────┬──────┘
       │ HTTP
       ▼
┌─────────────┐
│   Flask API │
│   (app.py)  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ MySQL MCP   │
│   Server    │
└──────┬──────┘
       │
       ▼
┌─────────────┐    ┌──────────────┐
│   MySQL     │    │ AWS Bedrock  │
│  Database   │    │  (AI Models) │
└─────────────┘    └──────────────┘
```

## API Endpoints

### POST /api/chat
Send a chat message

**Request:**
```json
{
  "message": "How many tables are there?",
  "session_id": "optional-session-id"
}
```

**Response:**
```json
{
  "response": "There are 132 tables in the database...",
  "session_id": "uuid-session-id",
  "timestamp": "2025-11-21T..."
}
```

### GET /api/sessions
Get recent chat sessions

**Response:**
```json
{
  "sessions": [
    {
      "session_id": "uuid",
      "preview": "How many tables...",
      "created_at": "2025-11-21T...",
      "message_count": 4
    }
  ]
}
```

### GET /api/history/:session_id
Get chat history for a session

**Response:**
```json
{
  "session_id": "uuid",
  "messages": [
    {
      "role": "user",
      "content": "How many tables?",
      "timestamp": "2025-11-21T..."
    },
    {
      "role": "assistant",
      "content": "There are 132 tables...",
      "timestamp": "2025-11-21T..."
    }
  ]
}
```

### POST /api/new-session
Create a new chat session

**Response:**
```json
{
  "session_id": "uuid"
}
```

## Project Structure

```
chatbot/
├── app.py                    # Flask backend
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── templates/
│   └── index.html           # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css        # Styling
│   └── js/
│       └── app.js           # Frontend JavaScript
```

## Configuration

The chatbot automatically uses the MySQL MCP server configuration from:
`/Users/vaibhav.manjule/Documents/heckathon/mysql-mcp-server/`

No additional configuration needed if MCP server is already set up!

## AI Models Used

- **Claude Sonnet 4** (`apac.anthropic.claude-sonnet-4-20250514-v1:0`) - Main reasoning
- **Claude Haiku** (`apac.anthropic.claude-3-haiku-20240307-v1:0`) - SQL generation
- **Nova Lite** (`apac.amazon.nova-lite-v1:0`) - Response formatting

## Features Implemented

✅ Real-time chat interface  
✅ Session management  
✅ Chat history  
✅ Voice input (Web Speech API)  
✅ Responsive design  
✅ Loading indicators  
✅ Error handling  
✅ Modern gradient UI  
✅ Message formatting  
✅ Recent queries display  

## Browser Compatibility

- ✅ Chrome/Edge (Full support including voice)
- ✅ Firefox (Chat only, no voice)
- ✅ Safari (Chat only, no voice)
- ✅ Mobile browsers (Responsive design)

## Production Deployment

For production use, consider:

1. **Database Sessions**: Use Redis or database for session storage
2. **Authentication**: Add user authentication
3. **Rate Limiting**: Implement API rate limiting
4. **HTTPS**: Use SSL certificates
5. **Process Manager**: Use Gunicorn/uWSGI
6. **Reverse Proxy**: Use Nginx
7. **Environment Variables**: Move secrets to env vars

## Troubleshooting

### Port Already in Use
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9
```

### MySQL Connection Issues
- Ensure MySQL MCP server is configured correctly
- Check `mcp.json` credentials
- Verify MySQL is running

### AWS Bedrock Errors
- Check AWS credentials are valid
- Verify Bedrock models are available in your region
- Ensure IAM permissions are correct

## Development

```bash
# Run in debug mode
python app.py

# The server will reload automatically on code changes
```

## Support

For issues or questions:
1. Check the logs in terminal
2. Verify MySQL MCP server is working
3. Test AWS credentials: `aws sts get-caller-identity`

---

**Built with ❤️ using Flask, AWS Bedrock, and MySQL MCP Protocol**

