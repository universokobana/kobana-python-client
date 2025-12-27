# Kobana API Reference

## Base URLs

| Environment | URL |
|-------------|-----|
| Production | `https://api.kobana.com.br` |
| Sandbox | `https://api-sandbox.kobana.com.br` |

## Authentication

All requests require Bearer Token authentication:

```
Authorization: Bearer YOUR_API_TOKEN
```

## Common Headers

| Header | Required | Description |
|--------|----------|-------------|
| Authorization | Yes | Bearer token |
| User-Agent | No | Client identifier |
| X-Idempotency-Key | No | Prevent duplicate operations |
| Content-Type | Yes | application/json |

## Pagination

List endpoints support pagination:

| Parameter | Default | Max | Description |
|-----------|---------|-----|-------------|
| page | 1 | - | Page number |
| per_page | 25 | 50 | Items per page |

Response headers include:
- `X-Total-Count`: Total number of records
- `X-Total-Pages`: Total number of pages
- `Link`: Navigation links (first, prev, next, last)

---

## Bank Billet Accounts

### Create Bank Billet Account
```
POST /v1/bank_billet_accounts
```

**Request Body:**
```json
{
    "bank_contract_slug": "string",
    "beneficiary_name": "string",
    "beneficiary_cnpj_cpf": "string",
    "beneficiary_address": "string",
    "beneficiary_address_number": "string",
    "beneficiary_address_neighborhood": "string",
    "beneficiary_address_city_name": "string",
    "beneficiary_address_state": "string",
    "beneficiary_address_zipcode": "string",
    "kind": "string"
}
```

### List Bank Billet Accounts
```
GET /v1/bank_billet_accounts
```

**Query Parameters:**
- `page`: Page number
- `per_page`: Items per page

### Get Bank Billet Account
```
GET /v1/bank_billet_accounts/{id}
```

### Update Bank Billet Account
```
PUT /v1/bank_billet_accounts/{id}
```

### Request Account Homologation
```
GET /v1/bank_billet_accounts/{id}/ask
```

### Validate/Homologate Account
```
PUT /v1/bank_billet_accounts/{id}/validate
```

### Set as Default Account
```
PUT /v1/bank_billet_accounts/{id}/set_default
```

---

## Bank Billets

### Create Bank Billet
```
POST /v1/bank_billets
```

**Request Body:**
```json
{
    "bank_billet_account_id": 123,
    "amount": 100.00,
    "expire_at": "2024-12-31",
    "customer_person_name": "string",
    "customer_cnpj_cpf": "string",
    "customer_email": "string",
    "customer_phone_number": "string",
    "customer_address": "string",
    "customer_address_number": "string",
    "customer_address_neighborhood": "string",
    "customer_city_name": "string",
    "customer_state": "string",
    "customer_zipcode": "string",
    "description": "string",
    "instructions": "string",
    "document_number": "string",
    "discount_type": "percentage|fixed",
    "discount_value": 0,
    "discount_limit_date": "2024-12-25",
    "interest_type": "percentage|daily_fixed",
    "interest_value": 0,
    "fine_type": "percentage|fixed",
    "fine_value": 0
}
```

### List Bank Billets
```
GET /v1/bank_billets
```

**Query Parameters:**
- `bank_billet_account_id`: Filter by account
- `status`: Filter by status
- `our_number`: Filter by our number
- `cnpj_cpf`: Filter by customer document
- `created_from`, `created_to`: Creation date range
- `expire_from`, `expire_to`: Expiration date range
- `paid_from`, `paid_to`: Payment date range
- `registered_from`, `registered_to`: Registration date range
- `page`, `per_page`: Pagination

**Status Values:**
- `generating`: Being generated
- `generation_failed`: Generation failed
- `validation_failed`: Validation failed
- `opened`: Open/pending payment
- `canceled`: Canceled
- `paid`: Paid
- `overdue`: Overdue
- `blocked`: Blocked
- `chargeback`: Chargeback

### Get Bank Billet
```
GET /v1/bank_billets/{id}
```

### Cancel Bank Billet
```
PUT /v1/bank_billets/{id}/cancel
```

### Duplicate Bank Billet
```
POST /v1/bank_billets/{id}/duplicate
```

---

## Pix Charges

### Create Pix Charge
```
POST /v1/pix_charges
```

**Request Body:**
```json
{
    "amount": 100.00,
    "expire_in_seconds": 3600,
    "customer_person_name": "string",
    "customer_cnpj_cpf": "string",
    "customer_email": "string",
    "description": "string"
}
```

### List Pix Charges
```
GET /v1/pix_charges
```

### Get Pix Charge
```
GET /v1/pix_charges/{id}
```

---

## Error Responses

### 401 Unauthorized
```json
{
    "status": 401,
    "errors": [
        {
            "title": "Unauthorized",
            "code": "unauthorized",
            "detail": "Invalid or missing API token"
        }
    ]
}
```

### 404 Not Found
```json
{
    "status": 404,
    "errors": [
        {
            "title": "Not Found",
            "code": "not_found",
            "detail": "Resource not found"
        }
    ]
}
```

### 422 Validation Error
```json
{
    "errors": {
        "amount": ["is required", "must be greater than 0"],
        "customer_cnpj_cpf": ["is invalid"]
    }
}
```

### 500 Internal Server Error
```json
{
    "status": 500,
    "errors": [
        {
            "title": "Internal Server Error",
            "code": "internal_error",
            "detail": "An unexpected error occurred"
        }
    ]
}
```
