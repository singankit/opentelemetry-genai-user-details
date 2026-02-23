# OpenTelemetry User Attributes for GenAI - Quick Reference

## Standard User Attributes (OpenTelemetry Semantic Conventions)

Reference: https://opentelemetry.io/docs/specs/semconv/registry/attributes/user/

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `user.id` | string | User identifier (username, client_id, email, etc.) | `"user_12345"`, `"admin@company.com"`, `"service_account_bot"` |
| `user.role` | string | Actual/assumed role the client is making the request with | `"end_user"`, `"administrator"`, `"service"`, `"guest"` |
| `user.scope` | string | Scopes or granted authorities the client currently possesses | `"read:content generate:text"`, `"admin:*"`, `"api:generate"` |

## Span Hierarchy Example

```
genai.chat.completion (parent span)
├── Attributes:
│   ├── user.id: "user_12345"
│   ├── user.role: "end_user"
│   ├── user.scope: "read:content generate:text"
│   ├── gen_ai.system: "azure_openai"
│   ├── gen_ai.request.model: "gpt-4"
│   ├── gen_ai.operation.name: "chat"
│   └── gen_ai.request.prompt: "What is OpenTelemetry?"
│
├── genai.request.prepare (child span)
│   └── Attributes:
│       └── step: "tokenization"
│
├── genai.request.execute (child span)
│   └── Attributes:
│       ├── step: "api_call"
│       ├── gen_ai.response.id: "chatcmpl-abc123"
│       ├── gen_ai.usage.prompt_tokens: 25
│       ├── gen_ai.usage.completion_tokens: 50
│       └── gen_ai.usage.total_tokens: 75
│
└── genai.response.process (child span)
    └── Attributes:
        └── step: "formatting"
```

## Code Pattern: Adding User Attributes

### Basic Pattern

```python
from opentelemetry import trace

def add_user_attributes_to_span(user_context):
    """Add user attributes to the current active span"""
    current_span = trace.get_current_span()
    
    if current_span.is_recording():
        current_span.set_attribute("user.id", user_context.user_id)
        current_span.set_attribute("user.role", user_context.role)
        current_span.set_attribute("user.scope", user_context.scope)
```

### Usage with Tracer

```python
tracer = trace.get_tracer(__name__)

with tracer.start_as_current_span("genai.chat.completion") as span:
    # Add user context
    add_user_attributes_to_span(user_context)
    
    # Add GenAI attributes
    span.set_attribute("gen_ai.system", "azure_openai")
    span.set_attribute("gen_ai.request.model", "gpt-4")
    
    # Make API call (instrumented automatically)
    response = client.chat.completions.create(...)
```

## Common Use Cases

### 1. Web API Request

```python
# Extract user from authentication
user_context = extract_user_from_jwt(request.headers.get('Authorization'))

# User context is automatically propagated to all child spans
with tracer.start_as_current_span("api.handle_request"):
    add_user_attributes_to_span(user_context)
    # ... rest of request handling
```

### 2. Background Job

```python
# Load user context from job metadata
user_context = UserContext(
    user_id=job.created_by,
    role="background_worker",
    scope="job:execute"
)

with tracer.start_as_current_span("job.execute"):
    add_user_attributes_to_span(user_context)
    # ... job execution
```

### 3. Service-to-Service Call

```python
# Service account context
user_context = UserContext(
    user_id="service_ai_pipeline",
    role="service",
    scope="internal:api"
)

with tracer.start_as_current_span("service.call"):
    add_user_attributes_to_span(user_context)
    # ... service call
```

## Benefits Matrix

| Benefit | Business Value | Technical Value |
|---------|----------------|-----------------|
| **Audit Trail** | Regulatory compliance, legal protection | Complete request history per user |
| **Usage Analytics** | Understand user behavior, optimize UX | Query patterns, identify power users |
| **Cost Attribution** | Chargeback to departments/teams | Track token usage by user/role |
| **Security** | Detect abuse, unauthorized access | Monitor anomalous patterns |
| **Performance** | SLA monitoring per user tier | Identify user-specific issues |
| **Debugging** | Faster issue resolution | Filter traces by affected user |

## Querying Traces (Examples)

### Find all requests by a specific user
```sql
SELECT * FROM traces 
WHERE user.id = 'user_12345'
```

### Find expensive operations by user role
```sql
SELECT user.role, AVG(gen_ai.usage.total_tokens)
FROM traces
WHERE gen_ai.operation.name = 'chat'
GROUP BY user.role
```

### Identify unauthorized access attempts
```sql
SELECT user.id, user.role, COUNT(*)
FROM traces
WHERE http.status_code = 403
GROUP BY user.id, user.role
```

## Production Checklist

- [ ] Replace ConsoleSpanExporter with OTLP exporter
- [ ] Configure proper authentication (JWT, OAuth, etc.)
- [ ] Validate user tokens before adding attributes
- [ ] Implement rate limiting per user
- [ ] Set up alerting for suspicious patterns
- [ ] Configure trace sampling for high-volume users
- [ ] Ensure PII compliance (hash/redact sensitive data)
- [ ] Set up trace retention policies
- [ ] Configure backend trace storage (Jaeger, Tempo, etc.)
- [ ] Test with load to ensure performance

## Integration with Observability Backends

### Jaeger
```python
from opentelemetry.exporter.jaeger.thrift import JaegerExporter

exporter = JaegerExporter(
    agent_host_name="localhost",
    agent_port=6831,
)
```

### Grafana Tempo
```python
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

exporter = OTLPSpanExporter(
    endpoint="http://tempo:4317",
    insecure=True
)
```

### Azure Monitor
```python
from azure.monitor.opentelemetry.exporter import AzureMonitorTraceExporter

exporter = AzureMonitorTraceExporter(
    connection_string="InstrumentationKey=your-key"
)
```

## References

- [OpenTelemetry User Attributes Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/registry/attributes/user/)
- [OpenTelemetry Python Documentation](https://opentelemetry.io/docs/languages/python/)
- [OpenTelemetry API Specification](https://opentelemetry.io/docs/specs/otel/)
- [Azure OpenAI Service](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
