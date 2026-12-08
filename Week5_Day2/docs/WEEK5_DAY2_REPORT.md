
# Week 5 - Day 2: RAG + Enterprise Data

## 1. Objective

Understand enterprise data connectors, implement a Jira connector, create predefined safe SQL templates, and enforce database access control.

## 2. Enterprise Connectors

### Salesforce
- Library: simple_salesforce
- Query language: SOQL
- Authentication: Salesforce username, password and security token (or supported OAuth flow).
- Purpose: Retrieve CRM records such as customers, accounts and opportunities.
- Example: Query customer account records using SOQL.

### SharePoint
- API: Microsoft Graph API
- Authentication: MSAL (Microsoft Authentication Library).
- Purpose: Access SharePoint sites, document libraries and files.
- Example: Retrieve files from a SharePoint document library.

### Google Drive
- API: Google Drive API
- Method: files().list()
- Authentication: Google OAuth 2.0.
- Purpose: List and retrieve files stored in Google Drive.
- Example: List the first 10 files in Google Drive.

### Jira
- API: Jira REST API
- Query language: JQL (Jira Query Language).
- Authentication: Jira email and API token.
- Implementation: Python requests library.
- Purpose: Retrieve project issues, summaries and statuses.

## 3. Jira Connector Implementation

File: enterprise_data/connectors/jira_connector.py

Implemented a Jira Cloud connector using:
- Python requests
- HTTP Basic Authentication
- Environment variables
- Bounded JQL query
- Maximum result limit of 10

JQL query:

created >= -365d ORDER BY created DESC

Execution:

python -m enterprise_data.connectors.jira_connector

Result:

Total issues fetched: 10

Successfully retrieved 10 Jira issues from project KAN.

## 4. Database Configuration

Database: week5_enterprise

Tables:
- customers
- orders
- employees
- leaves
- support_tickets

Database user: week5_reader

Access control:
- SELECT permission granted.
- No INSERT, UPDATE or DELETE permission granted.
- No table ownership granted.

Database connection is configured using environment variables in .env.

## 5. Predefined SQL Templates

File: enterprise_data/sql_templates/templates.py

Three predefined SQL templates were implemented.

### Template 1: orders_by_customer

Retrieves orders belonging to a specific customer.

Parameter: customer_id (positive integer).

### Template 2: leave_balance

Retrieves employee leave information, including:
- Total leave
- Approved leave used
- Remaining leave

Parameter: employee_id (positive integer).

### Template 3: open_tickets

Retrieves support tickets filtered by an approved status.

Allowed statuses:
- Open
- In Progress

Parameter: status (string).

## 6. Parameter Validation and SQL Safety

File: enterprise_data/sql_templates/executor.py

Implemented:
- Template name validation.
- Dictionary parameter validation.
- Positive integer validation for customer_id.
- Positive integer validation for employee_id.
- Allowed ticket status validation.
- Parameterized SQL execution using psycopg2.

The LLM is not allowed to generate arbitrary SQL.
It can only select predefined templates and provide validated parameters.

## 7. Security Testing

### Test 1: Database Connection

Result: PASSED

Connected successfully using week5_reader.

### Test 2: SQL Templates

Result: PASSED

All three predefined SQL templates executed successfully.

### Test 3: SQL Injection

Malicious input:

1; DROP TABLE orders;

Result: BLOCKED

Error:

customer_id must be a positive integer

### Test 4: Read-only Database Access

Attempted:

DROP TABLE orders;

Result: BLOCKED

PostgreSQL error:

ERROR: must be owner of table orders
SQLSTATE: 42501

The orders table remained protected.

## 8. Conclusion

Successfully implemented a Jira enterprise connector, three predefined SQL templates, PostgreSQL read-only access and parameter validation.

SQL injection attempts and destructive database operations were blocked.

The implementation demonstrates a safer approach to connecting LLM applications with enterprise data.
