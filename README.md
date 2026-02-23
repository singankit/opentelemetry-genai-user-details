# OpenTelemetry GenAI User Details

A Python project demonstrating how to capture user information in OpenTelemetry spans for generative AI applications using Azure OpenAI.

> 🚀 **Quick Start**: New to the project? Start with [GETTING_STARTED.md](GETTING_STARTED.md) for a 5-minute tutorial!

## 📚 Documentation

- **[GETTING_STARTED.md](GETTING_STARTED.md)** - Quick start guide and tutorial
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Code patterns and reference
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Architecture and overview
- **README.md** (this file) - Complete documentation

## Overview

This project shows how to implement user tracking in OpenTelemetry when making calls to Azure OpenAI API. It uses the standard OpenTelemetry semantic conventions for user attributes:

- **`user.id`**: Unique user identifier (username, client_id, etc.)
- **`user.role`**: User's role (end_user, administrator, service, etc.)
- **`user.scope`**: User's permission scopes or granted authorities

Reference: [OpenTelemetry User Attributes](https://opentelemetry.io/docs/specs/semconv/registry/attributes/user/)

## Features

- ✅ OpenTelemetry instrumentation for OpenAI SDK
- ✅ User context propagation in traces
- ✅ Semantic conventions for user attributes
- ✅ Console span exporter for demo purposes
- ✅ Multiple user role examples (end user, admin, service account)
- ✅ Comprehensive span attributes for GenAI operations

## Prerequisites

- Python 3.12 or higher
- [uv](https://github.com/astral-sh/uv) package manager
- Azure OpenAI service account with deployment
- Azure CLI (`az login`) or another [DefaultAzureCredential](https://learn.microsoft.com/python/api/azure-identity/azure.identity.defaultazurecredential) method

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd opentelemetry-genai-user-details
```

2. Install dependencies using uv:
```bash
uv sync
```

## Configuration

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` with your Azure OpenAI settings:
```bash
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4
```

3. Sign in to Azure (the app uses `DefaultAzureCredential`, no API key needed):
```bash
az login
```

## Usage

### Option 1: Demo (No Azure OpenAI Required)

Run the demo script to see OpenTelemetry user tracking in action without needing Azure OpenAI credentials:

```bash
uv run python demo_user_tracking.py
```

This simulated demo shows:
- User attributes in spans (`user.id`, `user.role`, `user.scope`)
- GenAI operation spans with proper hierarchy
- Token usage tracking
- Three user types: end user, administrator, and service account

### Option 2: Real Azure OpenAI Integration

Run the full Azure OpenAI example:

```bash
uv run python azure_openai_with_user_tracking.py
```

This will execute three examples:
1. Regular user request
2. Administrator user request
3. Service account request

Each request will show:
- The actual OpenAI response
- Detailed telemetry spans in the console including user attributes

### Option 3: Flask Web Application

Run the Flask web API example to see user tracking in a web application context:

```bash
uv run python flask_app_example.py
```

Then make requests using curl (examples shown when the server starts):

```bash
# Chat request as end user
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -H "X-User-Id: user_12345" \
  -H "X-User-Role: end_user" \
  -d '{"message": "What is OpenTelemetry?"}'

# Get user conversations
curl http://localhost:5000/api/users/user_12345/conversations \
  -H "X-User-Id: user_12345" \
  -H "X-User-Role: end_user"
```

## Project Structure

```
.
├── pyproject.toml                      # Project dependencies managed by uv
├── azure_openai_with_user_tracking.py  # Azure OpenAI integration example
├── demo_user_tracking.py               # Simulated demo (no credentials needed)
├── flask_app_example.py                # Web API example with Flask
├── .env.example                        # Example environment variables
└── README.md                           # This file
```

## Key Components

### User Context

The `UserContext` class represents the current user:

```python
user = UserContext(
    user_id="user_12345",
    role="end_user",
    scope="read:content generate:text"
)
```

### Adding User Attributes

User attributes are added to the current span using OpenTelemetry semantic conventions.
User identity is automatically extracted from Azure credentials (JWT token claims):

```python
# Authenticate with Azure — user info comes from the credential
credential = DefaultAzureCredential()
user_context = get_user_context_from_credential(credential)

# user_context now contains: user_id (oid), name, email, role, scope, tenant_id
```

```python
def add_user_attributes_to_span(user_context: UserContext):
    current_span = trace.get_current_span()
    
    if current_span.is_recording():
        current_span.set_attribute("user.id", user_context.user_id)
        current_span.set_attribute("user.name", user_context.name)
        current_span.set_attribute("user.email", user_context.email)
        current_span.set_attribute("user.role", user_context.role)
        current_span.set_attribute("user.scope", user_context.scope)
```

### Instrumented Azure OpenAI Call

The OpenAI SDK is automatically instrumented, and user attributes are added to parent spans:

```python
with tracer.start_as_current_span("genai.chat.completion") as span:
    add_user_attributes_to_span(user_context)
    
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": "Hello!"}]
    )
```

## OpenTelemetry Semantic Conventions

This project follows OpenTelemetry semantic conventions for:

### User Attributes
- `user.id` - User identifier
- `user.role` - User role  
- `user.scope` - User permissions/scopes

### GenAI Attributes
- `gen_ai.system` - AI system name (azure_openai)
- `gen_ai.request.model` - Model name
- `gen_ai.operation.name` - Operation type (chat)
- `gen_ai.response.id` - Response ID
- `gen_ai.usage.prompt_tokens` - Prompt token count
- `gen_ai.usage.completion_tokens` - Completion token count
- `gen_ai.usage.total_tokens` - Total token count

## Production Deployment

For production use, replace the `ConsoleSpanExporter` with an OTLP exporter:

```python
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

otlp_exporter = OTLPSpanExporter(
    endpoint="your-otlp-endpoint:4317",
    headers={"api-key": "your-api-key"}
)
span_processor = BatchSpanProcessor(otlp_exporter)
tracer_provider.add_span_processor(span_processor)
```

## Benefits of User Tracking

1. **Audit Trail**: Track which users made which AI requests
2. **Usage Analytics**: Analyze AI usage patterns by user role
3. **Cost Attribution**: Attribute costs to specific users or departments
4. **Security**: Monitor for unauthorized access or suspicious patterns
5. **Compliance**: Meet regulatory requirements for AI usage tracking
6. **Performance**: Identify performance issues affecting specific users

## References

- [OpenTelemetry Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/)
- [OpenTelemetry Python SDK](https://opentelemetry.io/docs/languages/python/)
- [Azure OpenAI Service](https://azure.microsoft.com/en-us/products/ai-services/openai-service)
- [uv Package Manager](https://github.com/astral-sh/uv)

## License

MIT
