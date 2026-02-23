# Project Summary

## What This Project Does

This Python project demonstrates **how to capture user information in OpenTelemetry spans** when building generative AI applications. It specifically shows:

1. **User tracking** using OpenTelemetry semantic conventions (`user.id`, `user.role`, `user.scope`)
2. **Azure OpenAI integration** with automatic instrumentation
3. **Web API patterns** for user context propagation
4. **Multiple user types** (end users, administrators, service accounts)

## Why This Matters

In production GenAI applications, you need to:
- **Audit** who made which AI requests
- **Attribute costs** to specific users or departments
- **Monitor** usage patterns and detect abuse
- **Debug** issues affecting specific users
- **Comply** with regulations requiring request tracking

## Project Contents

### 📚 Documentation
- **README.md** - Complete project documentation
- **GETTING_STARTED.md** - Quick start guide (start here!)
- **QUICK_REFERENCE.md** - Comprehensive reference with code patterns

### 💻 Code Examples
1. **demo_user_tracking.py** - Simulated demo (no Azure credentials needed)
   - Best for learning the concepts
   - Shows span hierarchy and user attributes
   - Runs in ~5 seconds

2. **azure_openai_with_user_tracking.py** - Real Azure OpenAI integration
   - Requires Azure OpenAI credentials
   - Shows actual API calls with user tracking
   - Three examples: end user, admin, service account

3. **flask_app_example.py** - Web API with user tracking
   - Shows how to extract user from HTTP headers
   - Demonstrates authorization checks
   - Multiple endpoints with different patterns

### 🧪 Test Scripts
- **test_flask_api.ps1** - PowerShell test script (Windows)
- **test_flask_api.sh** - Bash test script (Linux/Mac)

### ⚙️ Configuration
- **.env.example** - Template for Azure OpenAI credentials
- **pyproject.toml** - Dependencies managed by `uv`

## Quick Start

```bash
# 1. Install dependencies
uv sync

# 2. Run the demo (no credentials needed)
uv run python demo_user_tracking.py

# 3. Look for "user.*" attributes in the span output
```

## Key Technical Concepts

### OpenTelemetry User Attributes

Following OpenTelemetry semantic conventions (https://opentelemetry.io/docs/specs/semconv/registry/attributes/user/):

| Attribute | Description | Example |
|-----------|-------------|---------|
| `user.id` | User identifier | `"user_12345"` |
| `user.role` | User role | `"administrator"` |
| `user.scope` | Permissions | `"read:* write:*"` |

### Code Pattern

```python
# 1. Create user context
user = UserContext(user_id="user_123", role="end_user", scope="read:content")

# 2. Create span and add user attributes
with tracer.start_as_current_span("operation") as span:
    add_user_attributes_to_span(user)
    # User context is now in the trace
```

### Benefits

✅ **Audit trail** - Know who made each request  
✅ **Cost attribution** - Track token usage per user  
✅ **Security** - Detect unauthorized access  
✅ **Performance** - Monitor SLAs per user tier  
✅ **Debugging** - Filter traces by affected user  

## Technology Stack

- **Language**: Python 3.12+
- **Package Manager**: uv (fast Rust-based package manager)
- **OpenTelemetry SDK**: Latest Python implementation
- **AI Service**: Azure OpenAI (GPT-4)
- **Web Framework**: Flask (optional, for API example)
- **Exporters**: Console (demo), OTLP (production-ready)

## Dependencies

Core packages installed via `uv`:
- `openai` - Azure OpenAI client
- `opentelemetry-api` - OpenTelemetry API
- `opentelemetry-sdk` - OpenTelemetry SDK
- `opentelemetry-instrumentation-openai` - Automatic OpenAI instrumentation
- `opentelemetry-exporter-otlp` - OTLP exporter for production
- `flask` - Web framework (for API example)
- `python-dotenv` - Environment variable management

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Your Application                        │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  User Context                                        │   │
│  │  - user_id: "user_12345"                           │   │
│  │  - role: "end_user"                                 │   │
│  │  - scope: "read:content generate:text"             │   │
│  └─────────────────────────────────────────────────────┘   │
│                           │                                  │
│                           ▼                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  OpenTelemetry Span                                  │   │
│  │  - user.id                                          │   │
│  │  - user.role                                        │   │
│  │  - user.scope                                       │   │
│  │  - gen_ai.system: "azure_openai"                   │   │
│  │  - gen_ai.request.model: "gpt-4"                   │   │
│  └─────────────────────────────────────────────────────┘   │
│                           │                                  │
│                           ▼                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Azure OpenAI API                                    │   │
│  │  (Automatically instrumented)                        │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
        ┌──────────────────────────────────┐
        │  OpenTelemetry Collector/Backend  │
        │  - Jaeger                         │
        │  - Grafana Tempo                  │
        │  - Azure Monitor                  │
        │  - Console (demo)                 │
        └──────────────────────────────────┘
```

## Example Output

When you run the demo, you'll see spans like this:

```json
{
    "name": "genai.chat.completion",
    "attributes": {
        "user.id": "user_12345",
        "user.role": "end_user",
        "user.scope": "read:content generate:text",
        "gen_ai.system": "azure_openai",
        "gen_ai.request.model": "gpt-4",
        "gen_ai.usage.total_tokens": 75
    }
}
```

## Production Deployment

To use in production:

1. **Replace Console Exporter** with OTLP:
   ```python
   from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
   exporter = OTLPSpanExporter(endpoint="your-collector:4317")
   ```

2. **Implement Real Authentication**:
   - Extract user from JWT tokens
   - Validate authentication
   - Query user roles from database

3. **Set Up Observability Backend**:
   - Jaeger for trace visualization
   - Grafana Tempo for scalable trace storage
   - Azure Monitor for Azure-native observability

4. **Configure Sampling**:
   - Sample high-volume users
   - Always sample errors
   - Implement adaptive sampling

## Learn More

- Start with **GETTING_STARTED.md** for hands-on tutorial
- Read **QUICK_REFERENCE.md** for code patterns
- Explore example files for implementation details
- Check [OpenTelemetry docs](https://opentelemetry.io/docs/) for deeper dive

## License

MIT

---

**Created with**: Python 3.12, uv package manager, OpenTelemetry SDK  
**Author**: Project demonstrating OpenTelemetry user tracking patterns  
**Last Updated**: 2026-02-23
