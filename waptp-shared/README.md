# WAPTP Shared Schemas and Contracts

This package contains shared types, schemas, and contracts used across all WAPTP services.

## Structure

- `schemas/` - Pydantic models for data validation
- `protos/` - gRPC protobuf definitions for service communication
- `constants/` - Shared constants and enums

## Usage

```python
from waptp_shared.schemas.target import Target, Scope
from waptp_shared.schemas.finding import Finding, Severity
```
