# Python Backend for Banking Project

This project is a backend system for a banking application, developed in Python. It includes an API for customer search, database integration, and infrastructure as code using Terraform on GCP.

## Project Structure

- `src/`: Contains the main application code (FastAPI, SQLAlchemy ORM).
- `tests/`: Contains isolated unit tests leveraging `pytest`.
- `terraform/`: Contains the Terraform scripts for GCP infrastructure deployment.
- `.github/workflows/`: Contains GitHub Actions pipelines.
- `Dockerfile`: Containerization setup for Google Cloud Run.
- `README.md`: This file.

## Features and Capabilities

Based on the required skills for a Senior Python Backend Developer in a regulated enterprise banking environment, the following features have been implemented:

### 1. Advanced SQL Skills & Database Modeling (SQLAlchemy)

The application handles dynamic filtering and deterministic pagination. Using SQLAlchemy, the `get_customers_advanced` method avoids raw SQL injection vulnerabilities by utilizing ORMs while executing advanced query conditions.

```python
# src/crud.py
def get_customers_advanced(db: Session, name: str = None, email: str = None, skip: int = 0, limit: int = 100):
    query = db.query(models.Customer)
    
    # Dynamic filtering (ilike for case-insensitive search)
    if name:
        query = query.filter(models.Customer.name.ilike(f"%{name}%"))
    if email:
        query = query.filter(models.Customer.email.ilike(f"%{email}%"))
        
    # Explicit sorting by ID guarantees consistent pagination for API consumers
    query = query.order_by(models.Customer.id.asc())
    
    return query.offset(skip).limit(limit).all()
```

### 2. Enterprise Logging and Observability

In modern banking systems securely logging actions is vital for auditing. Handled natively utilizing standard python logging configured in `main.py`. 

```python
# src/main.py
import logging

# Setup Logging for Enterprise environment observability
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

@app.post("/customers/", response_model=schemas.Customer)
def create_customer(customer: schemas.CustomerCreate, db: Session = Depends(get_db)):
    logger.info(f"Attempting to create generic customer with email: {customer.email}")
    db_customer = crud.get_customer_by_email(db, email=customer.email)
    if db_customer:
        logger.warning(f"Customer creation failed: Email {customer.email} already registered")
        raise HTTPException(status_code=400, detail="Email already registered")
```

### 3. Infrastructure as Code (Terraform) and GCP

Manages GCP resources automatically. It sets up a fully managed and backed up Cloud SQL PostgreSQL instance restricted to a Private VPC, mapped to a Google Cloud Run service logic.

```hcl
# terraform/main.tf
resource "google_sql_database_instance" "postgres_instance" {
  name             = "bank-postgres-db"
  database_version = "POSTGRES_14"
  region           = var.gcp_region

  settings {
    tier = "db-f1-micro"
    backup_configuration {
      enabled = true
      start_time = "02:00"
    }
    ip_configuration {
      ipv4_enabled = false
      private_network = var.vpc_network_id # Ensures security compliance
    }
  }
}

resource "google_cloud_run_service" "backend_service" {
  name     = "bank-customer-api"
  location = var.gcp_region
  # Integrates Cloud Run with Cloud SQL ...
}
```

### 4. Git-based Workflows and CI/CD Pipelines (GitHub Actions)

Continuous Integration enforces code reliability. Built a `.github/workflows/ci.yml` pipeline that spins up a test postgres database via services and completely tests the application upon push or pull request to the `main` branch.

```yaml
# .github/workflows/ci.yml
jobs:
  test:
    name: Run Unit Tests
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:14
        env:
          POSTGRES_USER: root
          POSTGRES_PASSWORD: root
          POSTGRES_DB: mydatabase
        ports:
          - 5432:5432
    steps:
      - uses: actions/checkout@v3
      - name: Install dependencies
        run: pip install -r src/requirements.txt
      - name: Run tests with pytest
        run: pytest tests/test_api.py -v
```

### 5. Automated Unit Testing (Pytest)

`pytest` testing setup to independently mock out and test FastApi routes, avoiding tampering with production databases natively utilizing dependency injection (`app.dependency_overrides`).

```python
# tests/test_api.py
def test_search_customers():
    # First create a customer
    client.post(
        "/customers/",
        json={"name": "Alice Smith", "email": "alice@example.com", "phone": "123"},
    )
    
    # Assert Advanced Search API correctly captures matches
    response = client.get("/customers/search?name=Alice")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["name"] == "Alice Smith"
```

## How to Run Locally and Test Capabilities

To successfully run and test this banking backend on your local machine, follow these configurations:

### 1. Database Setup (PostgreSQL)

The API expects a PostgreSQL instance running locally. You can quickly spin one up using Docker or a native installation.

**Using Docker:**
```powershell
docker run --name bank-postgres -e POSTGRES_USER=root -e POSTGRES_PASSWORD=root -e POSTGRES_DB=mydatabase -p 5432:5432 -d postgres:14
```

### 2. Environment Setup

It is highly recommended to isolate dependencies utilizing a Python virtual environment.

```powershell
# 1. Create a virtual environment
python -m venv venv

# 2. Activate the virtual environment
# Windows (PowerShell):
.\venv\Scripts\Activate
# Linux/macOS:
source venv/bin/activate

# 3. Install required packages
pip install -r src/requirements.txt
```

### 3. Running the Server Locally

Once the database is running and dependencies are installed, start the local `uvicorn` development server with live-reloading:

```powershell
# Run the FastAPI server natively
$env:PYTHONPATH='.'  # Important for package module discovery
uvicorn src.main:app --reload
```
You can then access the interactive Swagger UI API documentation and manual test runner by navigating to **[http://localhost:8000/docs](http://localhost:8000/docs)**.

### 4. Running Automated Unit Tests (Pytest)

The repository contains a robust testing suite that mocks out the production database with an isolated SQLite database to reliably guarantee the API features logic completely works. 

Execute the tests from the root of the project using `pytest`:

```powershell
# Set PYTHONPATH so pytest can discover the src module correctly
$env:PYTHONPATH='.'

# Execute the test suite
pytest tests/test_api.py -v
```
You should see output similar to this validating the test cases logic natively:
```
tests\test_api.py::test_read_main PASSED
tests\test_api.py::test_create_customer PASSED
tests\test_api.py::test_search_customers PASSED
```

### 5. Manual API Invocation (via Command Line)

If you prefer testing endpoints manually without utilizing Swagger UI, you can interact with the endpoints using `Invoke-RestMethod` (PowerShell) or `curl`:

#### 1. Create a Customer (POST)
**Path**: `POST /customers/`
```powershell
# PowerShell
Invoke-RestMethod -Uri http://localhost:8000/customers/ -Method Post -Body '{"name": "John Doe", "email": "johndoe@example.com", "phone": "123-456-7890"}' -ContentType "application/json"
```

#### 2. Get/Search Customers (GET)
**Path**: `GET /customers/search`
```powershell
# PowerShell
Invoke-RestMethod -Uri "http://localhost:8000/customers/search?name=John" -Method Get
```

#### 3. Get a specific Customer (GET)
**Path**: `GET /customers/{id}`
```powershell
# PowerShell
Invoke-RestMethod -Uri http://localhost:8000/customers/1 -Method Get
```

#### 4. Update a Customer (PUT)
**Path**: `PUT /customers/{id}`
```powershell
# PowerShell
Invoke-RestMethod -Uri http://localhost:8000/customers/1 -Method Put -Body '{"name": "John Smith", "email": "johnsmith@example.com", "phone": "098-765-4321"}' -ContentType "application/json"
```

#### 5. Delete a Customer (DELETE)
**Path**: `DELETE /customers/{id}`
```powershell
# PowerShell
Invoke-RestMethod -Uri http://localhost:8000/customers/1 -Method Delete
```
