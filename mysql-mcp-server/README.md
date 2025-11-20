# MySQL MCP Server with Strands Agents & AWS Bedrock

An intelligent agent system for querying MySQL databases using natural language, powered by the Model Context Protocol (MCP), Strands Agents framework, and AWS Bedrock AI models.

## 🌟 Features

- **Natural Language Queries**: Ask questions about your MySQL database in plain English
- **Multi-Model AI Architecture**: Uses specialized AWS Bedrock models for different tasks:
  - **Claude 3.5 Sonnet** for reasoning and orchestration
  - **Claude 3 Haiku** for SQL generation
  - **Amazon Nova Pro** for natural language response generation
- **MCP Protocol**: Leverages Model Context Protocol for standardized AI-database communication
- **Interactive CLI**: Real-time conversation interface with your database
- **Comprehensive Logging**: Detailed logs for debugging and monitoring
- **Schema Introspection**: Automatically discovers and uses database structure

## 🏗️ Architecture

```
┌─────────────┐         ┌──────────────────┐
│    User     │◄───────►│  Client (Agent)  │
│    (CLI)    │         │  Claude 3.5      │
└─────────────┘         └──────────────────┘
                               │
                               ├─► SQL Generation Agent (Claude Haiku)
                               ├─► Response Agent (Nova Pro)
                               │
                               ▼
                        ┌──────────────────┐
                        │   MCP Client     │
                        │  (Strands Tools) │
                        └──────────────────┘
                               │
                        MCP Protocol
                               │
                        ┌──────────────────┐
                        │   MCP Server     │
                        │   (server.py)    │
                        └──────────────────┘
                               │
                               ▼
                        ┌──────────────────┐
                        │ MySQL Database   │
                        └──────────────────┘
```

## 📋 Prerequisites

- **Python**: 3.10 or higher
- **MySQL**: 8.0 or higher
- **AWS Account**: With Bedrock access enabled
- **AWS Credentials**: Configured with appropriate permissions

## 🚀 Installation

### 1. Clone or Navigate to the Directory

```bash
cd mysql-mcp-server
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Or using pip with pyproject.toml:

```bash
pip install -e .
```

### 3. Configure MySQL Connection

Edit `mcp.json` with your MySQL connection details:

```json
{
    "command": "python",
    "args": ["server.py"],
    "env": {
        "MYSQL_HOST": "localhost",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "your_password",
        "MYSQL_DATABASE": "your_database"
    }
}
```

### 4. Configure AWS Credentials

Make sure your AWS credentials are configured:

```bash
# Option 1: AWS CLI
aws configure

# Option 2: Environment variables
export AWS_ACCESS_KEY_ID="your_access_key"
export AWS_SECRET_ACCESS_KEY="your_secret_key"
export AWS_DEFAULT_REGION="us-west-2"
```

### 5. Set Up Sample Database (Optional)

To create a sample database with test data:

```bash
# Configure environment variables
export MYSQL_HOST="localhost"
export MYSQL_USER="root"
export MYSQL_PASSWORD="your_password"
export MYSQL_DATABASE="testdb"

# Run setup script
python setup_database.py
```

This creates:
- **users** table (5 sample users)
- **products** table (10 sample products)
- **orders** table (8 sample orders)

## 💻 Usage

### Start the Client

```bash
python client.py
```

### Example Questions

Once the client is running, you can ask natural language questions:

```
> How many users are in the database?

> Show me all products in the Electronics category

> What are the total sales for each product?

> List all orders from users in the USA

> Find users who have placed more than 2 orders

> What is the average age of users by country?

> Show me the most expensive products

> Which products are low on stock (less than 30 items)?

> Find all pending orders

> What is the total revenue from completed orders?
```

### Exit the Client

Type `exit`, `quit`, or `q` to close the application.

## 🧩 Components

### MCP Server (`server.py`)

The MCP server provides tools for database operations:

- **`execute_query`**: Execute any SQL query
- **`get_tables`**: List all tables in the database
- **`get_table_schema`**: Get schema information for a table
- **`query_builder_helper`**: Get database structure to help build queries

### MCP Client (`client.py`)

The client orchestrates the query process:

1. Receives natural language question from user
2. Retrieves relevant schema information via MCP
3. Generates MySQL-compatible SQL using Claude Haiku
4. Executes query through MCP server
5. Formats results into natural language using Nova Pro
6. Presents answer to user

### Utility Module (`utility.py`)

Provides helper functions:
- Logging and error handling
- SQL string cleaning
- Configuration loading
- Data formatting

## 🔧 Configuration

### Model Selection

Edit `client.py` to change AI models:

```python
REASONING_MODEL = "us.anthropic.claude-3-5-sonnet-20241022-v2:0"
SQL_GENERATION_MODEL = "us.anthropic.claude-3-haiku-20240307-v1:0"
RESPONSE_GENERATION_MODEL = "us.amazon.nova-pro-v1:0"
```

### Region Configuration

Change the AWS region in `client.py`:

```python
AWS_REGION = "us-west-2"  # Change to your preferred region
```

## 📁 Project Structure

```
mysql-mcp-server/
├── server.py              # MCP server implementation
├── client.py              # MCP client with Strands Agents
├── utility.py             # Helper functions and utilities
├── mcp.json              # MCP server configuration
├── requirements.txt      # Python dependencies
├── pyproject.toml        # Project metadata
├── setup_database.py     # Sample database setup script
├── README.md             # This file
└── app_logs.log          # Application logs (generated)
```

## 🔍 How It Works

### Query Flow

1. **User Input**: User asks a natural language question
2. **Schema Discovery**: Agent retrieves relevant table schemas
3. **SQL Generation**: Claude Haiku generates MySQL-compatible SQL
4. **Query Execution**: MCP server executes query on MySQL
5. **Result Processing**: Raw data is returned to client
6. **Response Generation**: Nova Pro converts data to natural language
7. **User Response**: Clear answer is displayed to user

### Tool Chain

```
User Question
    ↓
query_builder_helper (MCP) → Get database schema
    ↓
generate_sql_statement → Generate SQL query
    ↓
execute_query (MCP) → Run query on MySQL
    ↓
generate_response → Create natural language answer
    ↓
User Answer
```

## 🛠️ Troubleshooting

### Connection Issues

**Problem**: Cannot connect to MySQL
```bash
# Check MySQL is running
mysql -u root -p

# Verify credentials in mcp.json
# Ensure MySQL port is correct (default: 3306)
```

**Problem**: AWS Bedrock access denied
```bash
# Verify AWS credentials
aws sts get-caller-identity

# Check Bedrock model access in AWS Console
# Ensure you're in a region with Bedrock support
```

### MCP Server Issues

**Problem**: MCP server won't start
```bash
# Test server independently
python server.py

# Check environment variables
echo $MYSQL_HOST
echo $MYSQL_USER
```

## 📊 Sample Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INT PRIMARY KEY,
    username VARCHAR(50),
    email VARCHAR(100),
    full_name VARCHAR(100),
    age INT,
    country VARCHAR(50),
    created_at TIMESTAMP,
    last_login TIMESTAMP
);
```

### Products Table
```sql
CREATE TABLE products (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    category VARCHAR(50),
    price DECIMAL(10, 2),
    stock INT,
    description TEXT,
    created_at TIMESTAMP
);
```

### Orders Table
```sql
CREATE TABLE orders (
    id INT PRIMARY KEY,
    user_id INT,
    product_id INT,
    quantity INT,
    total_amount DECIMAL(10, 2),
    status VARCHAR(20),
    order_date TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);
```

## 🔐 Security Considerations

- Store database credentials securely (use environment variables)
- Never commit `mcp.json` with real credentials to version control
- Use read-only database users when possible
- Implement query timeouts and rate limiting for production
- Sanitize user inputs in production environments

## 📚 Dependencies

- **strands-agents**: AI agent orchestration framework
- **strands-agents-tools**: Additional tools including MCP support
- **mysql-connector-python**: MySQL database connectivity
- **mcp**: Model Context Protocol implementation
- **boto3**: AWS SDK for Bedrock access

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- Add support for more database types (PostgreSQL, SQLite, etc.)
- Implement caching for frequently used queries
- Add query validation and safety checks
- Enhance error handling and recovery
- Add support for database modifications (with proper safeguards)
- Implement streaming responses for large datasets

## 📄 License

This project is provided as-is for educational and demonstration purposes.

## 🎯 Next Steps

1. **Try the sample database** - Run `setup_database.py` to get started quickly
2. **Connect your database** - Update `mcp.json` with your production database
3. **Customize models** - Experiment with different Bedrock models
4. **Extend functionality** - Add custom tools and agents for specific use cases
5. **Production deployment** - Add security, monitoring, and scaling features

## 💡 Tips

- Start with simple questions to understand the system
- The agent can handle complex multi-table joins
- Be specific in your questions for better results
- Check `app_logs.log` for detailed execution traces
- Use the sample questions as templates for your own queries

---

**Happy Querying! 🚀**

For questions or issues, please refer to the logs or check the AWS Bedrock and MCP documentation.

