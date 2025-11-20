# 🚀 MySQL MCP Server - Complete Instructions

## What You've Got

I've created a complete **MySQL MCP (Model Context Protocol) Server** with AWS Bedrock integration! This allows you to query MySQL databases using natural language powered by Claude and Amazon Nova models.

## 📦 Files Created

```
mysql-mcp-server/
├── server.py              # MCP server (handles MySQL operations)
├── client.py              # MCP client with Strands Agents & BedrockModel
├── utility.py             # Helper functions and logging
├── mcp.json              # MCP server configuration
├── requirements.txt      # Python dependencies
├── pyproject.toml        # Project metadata
├── setup_database.py     # Creates sample database with test data
├── test_connection.py    # Tests MySQL & AWS connectivity
├── run_demo.sh           # Interactive demo script
├── sample_questions.txt  # Example queries to try
├── README.md             # Complete documentation
├── QUICKSTART.md         # 5-minute quick start guide
└── INSTRUCTIONS.md       # This file
```

## 🎯 Quick Start (3 Commands)

### 1. Install Dependencies
```bash
cd /Users/vaibhav.manjule/Documents/heckathon/mysql-mcp-server
pip install -r requirements.txt
```

### 2. Configure MySQL in mcp.json
Edit `mcp.json` and update:
```json
{
    "env": {
        "MYSQL_HOST": "localhost",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "YOUR_PASSWORD_HERE",
        "MYSQL_DATABASE": "testdb"
    }
}
```

### 3. Set Up Test Database (Optional)
```bash
export MYSQL_HOST="localhost"
export MYSQL_USER="root"
export MYSQL_PASSWORD="your_password"
export MYSQL_DATABASE="testdb"

python setup_database.py
```

### 4. Run the Client!
```bash
python client.py
```

## 📊 What It Does

The system uses **three AI models** working together:

1. **Claude 3.5 Sonnet** - Main reasoning and orchestration
2. **Claude 3 Haiku** - Fast SQL query generation
3. **Amazon Nova Pro** - Natural language response generation

### Example Interaction:

```
> How many users are in the database?

AI: There are 5 users in the database.

> Show me all products in the Electronics category

AI: Here are the electronics products:
- Laptop ($999.99) - 50 in stock
- Smartphone ($699.99) - 100 in stock
- Headphones ($149.99) - 60 in stock
- Monitor ($299.99) - 35 in stock
```

## 🔧 Testing Your Setup

Run the connectivity test:
```bash
python test_connection.py
```

This checks:
- ✓ Python dependencies installed
- ✓ MySQL connection working
- ✓ AWS credentials configured
- ✓ Bedrock access enabled

## 💡 How to Use

### Start the Client:
```bash
python client.py
```

### Ask Natural Language Questions:
- "How many users are there?"
- "Show me all products under $100"
- "What's the total revenue from orders?"
- "Which users have never placed an order?"
- "Find all pending orders with customer details"

### Use the Demo Script:
```bash
./run_demo.sh
```

This provides an interactive menu to:
1. Install dependencies
2. Setup sample database
3. Run MCP client
4. Test MCP server
5. View configuration

## 🗄️ Sample Database

The `setup_database.py` script creates:

**Users Table** (5 users)
- Fields: id, username, email, full_name, age, country, created_at, last_login

**Products Table** (10 products)
- Fields: id, name, category, price, stock, description, created_at
- Categories: Electronics, Furniture, Appliances, Books

**Orders Table** (8 orders)
- Fields: id, user_id, product_id, quantity, total_amount, status, order_date
- Statuses: completed, pending, shipped

## 🔑 Configuration Details

### AWS Credentials

Make sure AWS credentials are configured:
```bash
aws configure
```

Or set environment variables:
```bash
export AWS_ACCESS_KEY_ID="your_key"
export AWS_SECRET_ACCESS_KEY="your_secret"
export AWS_DEFAULT_REGION="us-west-2"
```

### MySQL Connection

Three ways to configure:

1. **mcp.json** (recommended)
```json
{
    "env": {
        "MYSQL_HOST": "localhost",
        "MYSQL_USER": "root",
        ...
    }
}
```

2. **Environment Variables**
```bash
export MYSQL_HOST="localhost"
export MYSQL_USER="root"
export MYSQL_PASSWORD="password"
export MYSQL_DATABASE="testdb"
```

3. **Direct Edit** in `server.py`

## 🏗️ Architecture

```
User Question
     ↓
Claude 3.5 Sonnet (Orchestrator)
     ↓
Get Database Schema (MCP Tool)
     ↓
Claude Haiku (SQL Generation)
     ↓
Execute Query (MCP Tool)
     ↓
Amazon Nova Pro (Response Generation)
     ↓
Natural Language Answer
```

## 🛠️ Troubleshooting

### "Cannot connect to MySQL"
```bash
# Check MySQL is running
mysql -u root -p

# Test connection
mysql -h localhost -u root -p testdb

# On macOS
brew services list

# On Linux
sudo systemctl status mysql
```

### "AWS Bedrock Access Denied"
```bash
# Verify credentials
aws sts get-caller-identity

# Check region
aws configure get region

# Make sure you're using a Bedrock-enabled region
# Supported: us-east-1, us-west-2, ap-southeast-1, etc.
```

### "Module not found"
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Or install individually
pip install strands-agents strands-agents-tools mysql-connector-python mcp boto3
```

### "MCP server won't start"
```bash
# Test server independently
python server.py

# Check environment variables
echo $MYSQL_HOST
echo $MYSQL_USER

# View logs
tail -f app_logs.log
```

## 📚 Sample Questions

Try these questions (from `sample_questions.txt`):

**Basic:**
- How many users are in the database?
- Show me all tables
- List all products

**Filtering:**
- Show me products in the Electronics category
- Find users from the USA
- What products cost less than $100?

**Aggregation:**
- What is the total revenue?
- How many products in each category?
- What's the average user age?

**Joins:**
- Show orders with user and product names
- Which users have placed orders?
- What has john_doe ordered?

**Analytics:**
- Which country has the most users?
- Top 5 best-selling products
- Users who never ordered
- Products low on stock

## 🚀 Next Steps

1. **Try it out**: Run `python client.py` and ask questions
2. **Connect your database**: Update `mcp.json` with your real database
3. **Customize models**: Edit `client.py` to use different Bedrock models
4. **Extend functionality**: Add more tools or modify system prompts
5. **Production ready**: Add security, rate limiting, and error handling

## 📖 Additional Resources

- **Full Documentation**: `README.md`
- **Quick Start**: `QUICKSTART.md`
- **Sample Questions**: `sample_questions.txt`
- **Test Script**: `test_connection.py`
- **Demo Script**: `run_demo.sh`

## ✅ Verification Checklist

Before running the client, make sure:
- [ ] MySQL is installed and running
- [ ] Python 3.10+ is installed
- [ ] Dependencies are installed (`pip install -r requirements.txt`)
- [ ] AWS credentials are configured
- [ ] `mcp.json` has correct MySQL credentials
- [ ] Test database is created (optional: `python setup_database.py`)
- [ ] Connectivity test passes (`python test_connection.py`)

## 🎉 You're All Set!

Run the client and start querying your database with natural language:
```bash
python client.py
```

Type `exit` to quit when you're done.

---

**Need Help?**
- Check `README.md` for detailed documentation
- Run `python test_connection.py` to diagnose issues
- View `app_logs.log` for detailed execution logs
- Try `./run_demo.sh` for an interactive setup experience

Happy querying! 🚀

