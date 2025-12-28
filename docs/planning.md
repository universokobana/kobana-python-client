# Kobana Python SDK - Planning Document

## Overview

This document outlines the development plan for the Kobana Python SDK, a client library for accessing the Kobana financial automation API.

## API Analysis

### Authentication
- Bearer Token authentication via `Authorization` header
- Token provided during client configuration

### Main Resources

| Resource | Description | Operations |
|----------|-------------|------------|
| Bank Billet Accounts | Billing wallet management | Create, List, Get, Update, Validate, Set Default |
| Bank Billets | Invoice/boleto management | Create, List, Get, Cancel, Pay, Duplicate |
| Pix | Instant payment charges | Create, List, Get |
| Financial Account | Account management | Get, List |
| Account Balance | Balance queries | Get |

### API Endpoints Structure

Base URLs:
- Production: `https://api.kobana.com.br`
- Sandbox: `https://api-sandbox.kobana.com.br`

API Versions: `v1`, `v2`

## Architecture Design

### Project Structure

```
kobana-python-client/
├── kobana/
│   ├── __init__.py           # Package exports
│   ├── client.py             # KobanaClient class
│   ├── configuration.py      # Configuration management
│   ├── connection.py         # HTTP connection handling
│   ├── errors.py             # Custom exception classes
│   └── resources/
│       ├── __init__.py       # Resource exports
│       ├── base.py           # BaseResource class
│       ├── charge/
│       │   ├── __init__.py
│       │   ├── pix.py
│       │   └── bank_billet.py
│       └── financial/
│           ├── __init__.py
│           ├── bank_billet_account.py
│           └── account.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # pytest fixtures
│   ├── cassettes/            # VCR recordings
│   ├── test_client.py
│   ├── test_configuration.py
│   ├── test_connection.py
│   └── resources/
│       ├── test_bank_billet.py
│       ├── test_bank_billet_account.py
│       └── test_pix.py
├── pyproject.toml            # Project configuration
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
└── README.md                 # Documentation
```

### Core Components

#### 1. Configuration

```python
class Configuration:
    api_token: str
    environment: Literal["sandbox", "production"] = "sandbox"
    custom_headers: dict = {}
    debug: bool = False
    timeout: float = 30.0
```

Note: API version is defined per-resource (e.g., `/v1/bank_billets`), not globally configured.

#### 2. Client

Two usage patterns (following Ruby/Node.js SDKs):

**Global Configuration:**
```python
import kobana

kobana.configure(
    api_token="your-token",
    environment="sandbox"
)

# Access resources
billets = kobana.charge.bank_billet.all()
```

**Instance-based Configuration:**
```python
from kobana import KobanaClient

client = KobanaClient(
    api_token="your-token",
    environment="production"
)

billets = client.charge.bank_billet.all()
```

#### 3. Connection

- Uses `httpx` for HTTP requests (async-ready, modern API)
- Handles authentication headers
- Implements retry logic
- Provides debug logging

#### 4. Error Hierarchy

```python
KobanaError                    # Base exception
├── ConfigurationError         # Invalid configuration
├── ConnectionError            # Network issues
├── UnauthorizedError          # 401 responses
├── ResourceNotFoundError      # 404 responses
├── ValidationError            # 422 responses (with errors list)
└── APIError                   # Other API errors (with status, body)
```

#### 5. Base Resource

```python
class BaseResource:
    # Class methods
    @classmethod
    def create(cls, **attributes) -> Self

    @classmethod
    def find(cls, id: int) -> Self

    @classmethod
    def all(cls, **params) -> list[Self]

    @classmethod
    def find_by(cls, **params) -> Self | None

    # Instance methods
    def save(self) -> bool
    def update(self, **attributes) -> bool
    def delete(self) -> bool

    # Properties
    def new_record(self) -> bool
```

## Dependencies

| Package | Purpose |
|---------|---------|
| httpx | HTTP client (modern, async-ready) |
| python-dotenv | Environment variable loading |
| pytest | Testing framework |
| vcrpy | HTTP request recording |
| pytest-vcr | VCR integration for pytest |

## Implementation Steps

### Phase 1: Core Infrastructure
1. Set up project structure with pyproject.toml
2. Implement Configuration class
3. Implement Connection class with httpx
4. Implement error classes
5. Create BaseResource class

### Phase 2: Resources
1. Implement BankBillet resource
2. Implement BankBilletAccount resource
3. Implement Pix resource
4. Implement Account resources

### Phase 3: Client Integration
1. Implement KobanaClient class
2. Implement global configuration pattern
3. Create resource proxies (charge, financial)

### Phase 4: Testing
1. Set up pytest configuration
2. Configure VCR for request recording
3. Write unit tests for all components
4. Ensure token filtering in cassettes

### Phase 5: Documentation & Polish
1. Update README with usage examples
2. Add type hints throughout
3. Ensure .gitignore excludes sensitive files

## Security Considerations

### Token Protection
- Tokens loaded from environment variables only
- VCR cassettes must filter `Authorization` header
- `.env` file added to `.gitignore`
- `.env.example` provided without real tokens

### VCR Configuration
```python
@pytest.fixture(scope="module")
def vcr_config():
    return {
        "filter_headers": ["authorization", "Authorization"],
        "record_mode": "once",
        "cassette_library_dir": "tests/cassettes"
    }
```

## API Response Handling

### Pagination
```python
# List endpoints return paginated results
billets = BankBillet.all(page=1, per_page=50)

# Access pagination metadata
billets.total_pages
billets.current_page
billets.total_entries
```

### Error Responses
```json
{
    "errors": {
        "field_name": ["error message 1", "error message 2"]
    }
}
```

Or:
```json
{
    "status": 422,
    "errors": [
        {"title": "Error", "code": "invalid", "detail": "Description"}
    ]
}
```
