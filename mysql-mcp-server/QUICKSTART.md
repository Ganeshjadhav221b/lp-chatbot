# Quick Start Guide

Get up and running with MySQL MCP Server in 5 minutes!

## Step 1: Install MySQL

If you don't have MySQL installed:

### macOS
```bash
brew install mysql
brew services start mysql
```

### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install mysql-server
sudo systemctl start mysql
```

### Windows
Download from: https://dev.mysql.com/downloads/mysql/

## Step 2: Install Python Dependencies

```bash
cd mysql-mcp-server
pip install -r requirements.txt
```

## Step 3: Configure MySQL Access

Set your MySQL credentials:

```bash
export MYSQL_HOST="localhost"
export MYSQL_USER="root"
export MYSQL_PASSWORD="your_password"
export MYSQL_DATABASE="testdb"
```

Update `mcp.json` with these values.

## Step 4: Set Up Sample Database

```bash
python setup_database.py
```

This creates a test database with sample data:
- 5 users
- 10 products
- 8 orders

## Step 5: Configure AWS Credentials

Make sure you have AWS credentials with Bedrock access:

```bash
aws configure
```

Or set environment variables:
```bash
export AWS_ACCESS_KEY_ID="your_key"
export AWS_SECRET_ACCESS_KEY="your_secret"
export AWS_DEFAULT_REGION="us-west-2"
```

## Step 6: Run the Client

```bash
python client.py
```

## Step 7: Ask Questions!

Try these sample questions:

```
> How many users are in the database?
> Show me all products in the Electronics category
> What are the total sales for each product?
> Which users have placed orders?
```

## Troubleshooting

### MySQL Connection Error
```bash
# Test MySQL connection
mysql -u root -p

# Check if MySQL is running
sudo systemctl status mysql  # Linux
brew services list           # macOS
```

### AWS Bedrock Access Denied
```bash
# Verify AWS credentials
aws sts get-caller-identity

# Check you're in a Bedrock-supported region
# Supported regions: us-east-1, us-west-2, etc.
```

### Module Not Found Error
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Next Steps

- Try the sample questions in `sample_questions.txt`
- Connect to your own MySQL database
- Customize the AI models in `client.py`
- Read the full `README.md` for advanced features

## Common Commands

```bash
# Set up database
python setup_database.py

# Run the client
python client.py

# Test the MCP server
python server.py

# View logs
tail -f app_logs.log
```

Happy querying! 🚀

