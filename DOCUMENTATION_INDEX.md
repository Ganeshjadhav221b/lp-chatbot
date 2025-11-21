# 📚 Documentation Index

Quick reference guide to all documentation in this project.

---

## 🚀 Getting Started

Start here if you're new to the project:

1. **[README.md](README.md)** - **START HERE** - Complete project overview, quick start, features
2. **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture, data flows, design decisions

---

## 📖 Core Documentation

### Root Level

| Document | Description | When to Use |
|----------|-------------|-------------|
| [README.md](README.md) | Main project documentation | First-time setup, overview, quick start |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System architecture & design | Understanding system design, scaling considerations |
| [db_config.py](db_config.py) | Database configuration | Database credentials reference |

---

## 🌐 Chatbot Web Interface

Location: `chatbot/`

| Document | Description | When to Use |
|----------|-------------|-------------|
| [README.md](chatbot/README.md) | Chatbot service overview | Setting up web interface |
| [AUTHENTICATION_GUIDE.md](chatbot/AUTHENTICATION_GUIDE.md) | Authentication implementation | User auth setup, JWT configuration |
| [QUICKSTART_AUTH.md](chatbot/QUICKSTART_AUTH.md) | Quick auth reference | Fast auth setup, troubleshooting |
| [MOBILE_AUTH_GUIDE.md](chatbot/MOBILE_AUTH_GUIDE.md) | Mobile authentication | Mobile app integration |
| [SECURITY_VALIDATION_GUIDE.md](chatbot/SECURITY_VALIDATION_GUIDE.md) | Security features & validation | Security review, validation logic |
| [PROMPTS_GUIDE.md](chatbot/PROMPTS_GUIDE.md) | Prompt engineering guide | Customizing AI responses |
| [PROMPTS_CUSTOMIZATION.md](chatbot/PROMPTS_CUSTOMIZATION.md) | Prompt customization examples | Fine-tuning agent behavior |
| [DEACTIVATION_NEGOTIATION_GUIDE.md](chatbot/DEACTIVATION_NEGOTIATION_GUIDE.md) | Account deactivation workflow | Implementing retention logic |
| [PERFORMANCE_OPTIMIZATIONS.md](chatbot/PERFORMANCE_OPTIMIZATIONS.md) | Performance tips & tricks | Optimizing response time |

**Quick Commands:**
```bash
cd chatbot
./start.sh                    # Start web service
tail -f app_logs.log         # View logs
```

---

## 🗄️ MySQL MCP Server

Location: `mysql-mcp-server/`

| Document | Description | When to Use |
|----------|-------------|-------------|
| [README.md](mysql-mcp-server/README.md) | MySQL MCP overview | Understanding MySQL integration |
| [QUICKSTART.md](mysql-mcp-server/QUICKSTART.md) | Quick setup guide | Fast setup, common commands |
| [INSTRUCTIONS.md](mysql-mcp-server/INSTRUCTIONS.md) | Detailed setup instructions | Initial setup, troubleshooting |

**Quick Commands:**
```bash
cd mysql-mcp-server
python test_connection.py    # Test DB connection
python setup_database.py     # Setup sample data
python client.py            # Interactive client
```

---

## 📊 Elastic MCP Server

Location: `elastic/`

| Document | Description | When to Use |
|----------|-------------|-------------|
| [COF_FAILURE_LOGS_GUIDE.md](elastic/COF_FAILURE_LOGS_GUIDE.md) | COF failure log generation | Testing COF failure scenarios |

**Quick Commands:**
```bash
cd elastic
docker-compose up -d         # Start Elasticsearch
python log_generator.py      # Generate test logs
./test_search.sh            # Test log search
```

---

## 💳 LazyPay App

Location: `lazypay-app/`

| Document | Description | When to Use |
|----------|-------------|-------------|
| [README.md](lazypay-app/README.md) | LazyPay app frontend | Frontend setup, demo app |

**Quick Commands:**
```bash
cd lazypay-app
./start.sh                   # Start demo app
```

---

## 🔍 Quick Reference by Use Case

### I want to...

**Set up the project for the first time**
→ Start with [README.md](README.md)

**Understand the system architecture**
→ Read [ARCHITECTURE.md](ARCHITECTURE.md)

**Set up user authentication**
→ Follow [chatbot/AUTHENTICATION_GUIDE.md](chatbot/AUTHENTICATION_GUIDE.md)

**Configure the database**
→ Check [db_config.py](db_config.py) and [mysql-mcp-server/QUICKSTART.md](mysql-mcp-server/QUICKSTART.md)

**Customize AI responses**
→ Read [chatbot/PROMPTS_GUIDE.md](chatbot/PROMPTS_GUIDE.md)

**Test log analysis features**
→ Follow [elastic/COF_FAILURE_LOGS_GUIDE.md](elastic/COF_FAILURE_LOGS_GUIDE.md)

**Improve performance**
→ Check [chatbot/PERFORMANCE_OPTIMIZATIONS.md](chatbot/PERFORMANCE_OPTIMIZATIONS.md)

**Implement retention workflows**
→ Read [chatbot/DEACTIVATION_NEGOTIATION_GUIDE.md](chatbot/DEACTIVATION_NEGOTIATION_GUIDE.md)

**Secure the application**
→ Review [chatbot/SECURITY_VALIDATION_GUIDE.md](chatbot/SECURITY_VALIDATION_GUIDE.md)

**Set up mobile authentication**
→ Follow [chatbot/MOBILE_AUTH_GUIDE.md](chatbot/MOBILE_AUTH_GUIDE.md)

---

## 📂 File Structure

```
hackathon-humblers/
├── README.md                              ⭐ Start here
├── ARCHITECTURE.md                        📐 System design
├── DOCUMENTATION_INDEX.md                 📚 This file
├── db_config.py                          🔧 Database config
│
├── chatbot/                              🌐 Web Interface
│   ├── README.md
│   ├── AUTHENTICATION_GUIDE.md
│   ├── QUICKSTART_AUTH.md
│   ├── MOBILE_AUTH_GUIDE.md
│   ├── SECURITY_VALIDATION_GUIDE.md
│   ├── PROMPTS_GUIDE.md
│   ├── PROMPTS_CUSTOMIZATION.md
│   ├── DEACTIVATION_NEGOTIATION_GUIDE.md
│   └── PERFORMANCE_OPTIMIZATIONS.md
│
├── mysql-mcp-server/                     🗄️ Database Integration
│   ├── README.md
│   ├── QUICKSTART.md
│   └── INSTRUCTIONS.md
│
├── elastic/                              📊 Log Analysis
│   └── COF_FAILURE_LOGS_GUIDE.md
│
└── lazypay-app/                          💳 Frontend Demo
    └── README.md
```

---

## 🎯 Documentation by Role

### For Support Team
- [README.md](README.md) - Overview and usage
- [chatbot/README.md](chatbot/README.md) - Web interface guide
- [chatbot/QUICKSTART_AUTH.md](chatbot/QUICKSTART_AUTH.md) - Login guide

### For Developers
- [README.md](README.md) - Complete technical overview
- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture
- [chatbot/PROMPTS_GUIDE.md](chatbot/PROMPTS_GUIDE.md) - Prompt engineering
- [mysql-mcp-server/README.md](mysql-mcp-server/README.md) - Database integration
- [chatbot/PERFORMANCE_OPTIMIZATIONS.md](chatbot/PERFORMANCE_OPTIMIZATIONS.md) - Performance tips

### For DevOps/SRE
- [README.md](README.md) - Deployment section
- [ARCHITECTURE.md](ARCHITECTURE.md) - Infrastructure design
- [db_config.py](db_config.py) - Database configuration
- [chatbot/SECURITY_VALIDATION_GUIDE.md](chatbot/SECURITY_VALIDATION_GUIDE.md) - Security features

### For Product Managers
- [README.md](README.md) - Feature overview
- [chatbot/DEACTIVATION_NEGOTIATION_GUIDE.md](chatbot/DEACTIVATION_NEGOTIATION_GUIDE.md) - Retention workflows
- [chatbot/MOBILE_AUTH_GUIDE.md](chatbot/MOBILE_AUTH_GUIDE.md) - Mobile features

---

## 📝 Documentation Standards

All documentation follows these standards:

- **Clear headings** with emoji for visual scanning
- **Code examples** with syntax highlighting
- **Quick commands** in code blocks
- **Use cases** and practical examples
- **Troubleshooting** sections where applicable
- **Links** to related documentation

---

## 🔄 Keeping Documentation Updated

When making changes:

1. Update relevant documentation
2. Add examples if introducing new features
3. Update this index if adding/removing docs
4. Keep README.md in sync with major changes
5. Add troubleshooting tips for common issues

---

## 💡 Contributing to Documentation

Good documentation should be:

- **Clear**: Easy to understand
- **Concise**: No unnecessary information
- **Current**: Up to date with code
- **Complete**: Covers all aspects
- **Correct**: Technically accurate
- **Consistent**: Follows existing style

---

## 🆘 Need Help?

Can't find what you need?

1. Start with [README.md](README.md)
2. Check [ARCHITECTURE.md](ARCHITECTURE.md) for design details
3. Search this index for your use case
4. Review component-specific docs in subfolders
5. Check inline code documentation
6. Review logs for debugging

---

**Last Updated**: November 2025

*This index is maintained automatically. Add new documentation files to their respective sections.*

