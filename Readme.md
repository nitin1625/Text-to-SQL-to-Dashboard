# Text-to-SQL Dashboard: Complete Documentation

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [What Problem Does It Solve?](#what-problem-does-it-solve)
3. [How It Works](#how-it-works)
4. [Technical Architecture](#technical-architecture)
5. [Tech Stack](#tech-stack)
6. [System Flow](#system-flow)
7. [Key Features](#key-features)
8. [Setup & Installation](#setup--installation)
9. [Usage Guide](#usage-guide)
10. [API Documentation](#api-documentation)
11. [Database Schema](#database-schema)
12. [Future Enhancements](#future-enhancements)

---

##  Project Overview

**Project Name:** Text-to-SQL Dashboard Application

**Purpose:** Transform natural language questions into SQL queries and automatically generate interactive visualizations and dashboards from database results.

**Target Users:** 
- Business analysts without SQL knowledge
- Data analysts seeking quick insights
- Managers needing real-time business reports
- Anyone who needs to query databases using plain English

---

##  What Problem Does It Solve?

### The Challenge
Traditionally, getting insights from databases requires:
- Knowledge of SQL syntax
- Understanding database structure
- Manual chart creation
- Technical expertise

### The Solution
This application allows users to:
- Ask questions in plain English (e.g., "Show me sales by region")
- Automatically convert questions to SQL queries
- Execute queries on the database
- Generate interactive charts and dashboards
- No coding or SQL knowledge required

### Real-World Example
**Before:** "I need to write a JOIN query to get sales data grouped by region..."
**After:** Simply type "What are the total sales by region?" and get instant charts!

---

##  How It Works

### Simple Explanation (Non-Technical)
1. **You Ask**: Type a question in plain English
2. **AI Understands**: System converts your question to database language (SQL)
3. **Database Responds**: Fetches the requested data
4. **Visual Display**: Creates beautiful charts automatically
5. **Interactive Dashboard**: Explore data with clicks and filters

### Technical Explanation
1. **Natural Language Processing**: LLM (Large Language Model) processes user input
2. **SQL Generation**: Converts natural language to structured SQL query
3. **Query Execution**: Runs SQL against connected database
4. **Data Processing**: Pandas processes result sets
5. **Visualization Engine**: Generates appropriate chart types
6. **Dashboard Rendering**: Displays interactive visualizations

---

## Technical Architecture

```
┌─────────────────┐
│   User Input    │ (Natural Language Question)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Frontend UI   │ (React/Streamlit/HTML)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Backend API   │ (FastAPI)
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌────────┐ ┌──────────────┐
│  Agno+
 	LLM  │ │   Database   │
│(Gemini)│ │ PostgreSQL)  │
└───┬────┘ └──────┬───────┘
    │             │
    │ SQL Query   │
    └──────┬──────┘
           │
           ▼
    ┌──────────────┐
    │ Data         │
    │ Processing   │
    │ (Pandas)     │
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │ Visualization│
    │ Engine       │
    │ (Plotly/     │
    │  Chart.js)   │
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │  Dashboard   │
    │   Display    │
    └──────────────┘
```

---

## Tech Stack

### Frontend Layer
| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **React.js** / **Streamlit** | User Interface | Interactive, responsive UI |
| **HTML/CSS** | Structure & Styling | Standard web technologies |
| **JavaScript** | Client-side logic | Dynamic interactions |
| **Tailwind CSS** / **Bootstrap** | Styling framework | Quick, modern design |

### Backend Layer
| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **Python** | Core programming language | Rich data science ecosystem |
|  **FastAPI** | Web framework | Lightweight, RESTful APIs |
| **SQLAlchemy** | Database ORM | Database abstraction |
| **Pandas** | Data manipulation | Powerful data processing |

### AI/ML Layer
| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **Gemini API** / **Agno** | Text-to-SQL conversion | Advanced NLP capabilities |
| **LangChain** | LLM orchestration | Structured AI workflows |
| **Custom Prompts** | Query optimization | Accurate SQL generation |

### Database Layer
| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **MySQL** / **PostgreSQL** | Primary database | Robust, scalable |
| **SQLite** | Development/Testing | Lightweight, file-based |
| **Database Connectors** | Multi-DB support | Flexibility |

### Visualization Layer
| Technology | Purpose | Why Chosen |
|------------|---------|------------|
| **Plotly** | Interactive charts | Rich visualization library |
| **Chart.js** | Web charts | Lightweight, responsive |
| **Pandas** (Optional) | Profile Report | Enterprise dashboards |

---

##  System Flow

### Detailed Step-by-Step Flow

#### Step 1: User Input
```
User enters: "What are the top 5 products by sales?"
```

#### Step 2: Frontend Processing
- Input validation
- Send request to backend API
- Show loading indicator

#### Step 3: Backend Receives Request
```python
@app.route('/get_data_from_query', methods=['POST'])
def process_query():
    user_question = request.json['query']
```

#### Step 4: Database Schema Retrieval
```python
# Get table structure for context
schema = get_database_schema()
# Schema includes: table names, columns, data types, relationships
```

#### Step 5: LLM Processing
```python
# Construct prompt for AI
prompt = f"""
Given this database schema:
{schema}

Convert this question to SQL:
{user_question}

Return only valid SQL query with explanation.
"""

# Call AI API
sql_query = agent.query(prompt)
```

**Example Output:**
```sql
SELECT
  c.description AS client_description,
  SUM(rci.total) AS total_revenue
FROM rcti_invoiceitem AS rci
JOIN client AS c
  ON rci.refbooking = c.id
GROUP BY
  c.description
ORDER BY
  total_revenue DESC
LIMIT 100;
```

```explanation:
The query retrieves the client description and the total revenue generated from each client's invoices. It joins the `rcti_invoiceitem` table with the `client` table on the respective booking IDs and groups the results by client description, summing 
the total invoice amount for each client. Finally, it orders the results by total revenue in descending order and limits the 
output to the top 100 clients. This provides a view of which clients generate the most revenue.
```

#### Step 6: Query Validation
```python
# Validate SQL syntax
# Check for dangerous operations (DROP, DELETE without WHERE)
# Ensure query matches schema
```

#### Step 7: Query Execution
```python
# Execute on database
df = pd.read_sql_query(sql_query, database_connection)
```

**Result DataFrame:**
```
| product_name | total_sales |
|--------------|-------------|
| Product A    | 150000      |
| Product B    | 125000      |
| Product C    | 98000       |
| Product D    | 87000       |
| Product E    | 76000       |
```

#### Step 8: Response to Frontend
```json
{
	"query": request.query,
	"response": llm_response,
	"row_count": len(data),
	"data": data
        }
```

#### Step 9: Dashboard Rendering
- Display generated chart
- Show data table
- Enable interactions (zoom, filter, etc.)

---

## Key Features

### 1. Natural Language Querying
**What it does:** Type questions in plain English
**Example:** 
- "Show me monthly revenue trends"
- "Which customers bought more than $1000?"
- "Average order value by region"

### 2. Auto SQL Generation
**What it does:** Converts natural language to SQL automatically
**Benefits:**
- No SQL knowledge needed
- Syntax error prevention
- Optimized queries

### 3. Multi-Database Support
**Supported Databases:**
- MySQL
- PostgreSQL
- SQLite
- SQL Server
- Oracle


### 4. Query History
**What it does:** Saves past queries for reuse
**Benefits:**
- Quick access to common reports
- Learning from previous queries
- Template creation


---

## Setup & Installation

### Prerequisites
```bash
- Python 3.8+
- Database (MySQL/PostgreSQL)
- API Key (Gemini)
```


## 🔌 API Documentation

### Endpoints

#### 1. Process Natural Language Query to SQL query
```
POST /api/query
```

**Request:**
```json
{
  "query": "give me top 3 drivers so far",
  "session_id": "session1"
}
```

**Response:**
```json
{
  "session_id": "session1",
  "query": : "give me top 3 drivers so far"
  "output": "SELECT ...",
	"success" : True
}
```

#### 2. Get Data from Natural Language Query 
```
POST /get_data_from_query
```
**Request:**
```json
{
  "query": "give me top 3 drivers so far",
  "session_id": "session1"
}
```

**Response:**
```json
{
    "query": "give me top 3 drivers so far till now",
    "response": " select ...,
    "row_count": 3,
    "data": [
        {
            "firstname": "abcd",
            "secondname": "Android",
            "total_runs": 83930
        },
        {
            "firstname": "oprq",
            "secondname": "A",
            "total_runs": 76709
        },
        {
            "firstname": "lance",
            "secondname": "IOS",
            "total_runs": 42309
        }
    ]
}
```


---

## Database Schema

### Example Schema Structure

```sql
-- Users Table
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50),
    email VARCHAR(100),
    created_at TIMESTAMP
);

-- Products Table
CREATE TABLE products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    product_name VARCHAR(100),
    category VARCHAR(50),
    price DECIMAL(10,2)
);

-- Sales Table
CREATE TABLE sales (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    product_id INT,
    amount DECIMAL(10,2),
    sale_date DATE,
    region VARCHAR(50),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);
```

---

## Future Enhancements


### Technical Improvements
- **Performance Optimization** - Query caching, faster processing
- **Security Enhancements** - Role-based access control
- **Scalability** - Handle larger datasets
- **Better Error Handling** - More informative error messages
- **Testing** - Unit tests, integration tests
