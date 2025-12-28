# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Kobana Python SDK - A client library for the Kobana financial automation API (Brazilian banking: boletos, Pix). Requires Python 3.10+.

## Commands

```bash
# Install for development
pip install -e ".[dev]"

# Run all tests
pytest

# Run unit tests only
pytest tests/test_*.py tests/resources/

# Run integration tests only
pytest tests/integration/ -v

# Run a single test
pytest tests/test_client.py::TestKobanaClient::test_initialization_defaults -v

# Re-record VCR cassettes (requires KOBANA_API_TOKEN in .env)
rm tests/integration/cassettes/*.yaml && pytest tests/integration/

# Lint and format
ruff check --fix .
ruff format .

# Type check
mypy kobana
```

## Architecture

### SDK Structure

```
kobana/
├── __init__.py      # Global configure(), charge, financial exports
├── client.py        # KobanaClient + ChargeProxy + FinancialProxy
├── configuration.py # Configuration (loads from env vars)
├── connection.py    # HTTP handling with httpx
├── errors.py        # Exception hierarchy (KobanaError → specific errors)
└── resources/
    ├── base.py      # BaseResource with CRUD operations
    ├── charge/      # BankBillet, Pix
    └── financial/   # BankBilletAccount, Account
```

### Key Patterns

**Two usage patterns:**
1. Global: `kobana.configure(api_token=...)` then `kobana.charge.bank_billet.all()`
2. Instance: `client = KobanaClient(api_token=...)` then `client.charge.bank_billet.all()`

**Resources inherit from BaseResource** which provides:
- `create(**attrs)`, `find(id)`, `all(**params)`, `find_by(**params)`
- Instance methods: `save()`, `update(**attrs)`, `delete()`
- Each resource defines `_endpoint` with API version (e.g., `/v1/bank_billets`)

**API version is per-resource**, not global configuration.

### Testing

- Unit tests use mocks in `tests/`
- Integration tests use VCRpy cassettes in `tests/integration/cassettes/`
- VCR config filters Authorization headers from recordings
- Set `KOBANA_API_TOKEN` in `.env` to record new cassettes
