# Getting Started Guide

## Quick Start (5 minutes)

### 1. Install Dependencies

```bash
# Clone the repository
cd opentelemetry-genai-user-details

# Install dependencies with uv
uv sync
```

### 2. Run the Demo

No credentials needed - just run the simulated demo:

```bash
uv run python demo_user_tracking.py
```

You'll see:
- Three simulated GenAI requests (end user, admin, service account)
- Full OpenTelemetry span output showing user attributes
- Parent and child span hierarchy

### 3. Understand the Output

Look for the parent span named `genai.chat.completion` in the output:

```json
{
    "name": "genai.chat.completion",
    "attributes": {
        "user.id": "user_12345",
        "user.role": "end_user",
        "user.scope": "read:content generate:text",
        "gen_ai.system": "azure_openai",
        "gen_ai.request.model": "gpt-4",
        ...
    }
}
```

## Next Steps

### Try the Flask Web API Example

```bash
# Terminal 1: Start the Flask server
uv run python flask_app_example.py

# Terminal 2: Test the API
# On Windows:
.\test_flask_api.ps1

# On Linux/Mac:
bash test_flask_api.sh
```

### Try with Real Azure OpenAI

1. Create `.env` file:
```bash
cp .env.example .env
```

2. Edit `.env` with your Azure OpenAI endpoint and deployment:
```
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=gpt-4
```

3. Sign in to Azure (no API key needed):
```bash
az login
```

4. Run the Azure OpenAI example:
```bash
uv run python azure_openai_with_user_tracking.py
```

The script will automatically extract your identity (name, email, object ID, roles, scopes) from the Azure credential and attach it to every span.

## Key Concepts

### User Context Object

```python
class UserContext:
    def __init__(self, user_id: str, role: str = None, scope: str = None):
        self.user_id = user_id
        self.role = role
        self.scope = scope
```

### Adding User Attributes to Spans

```python
def add_user_attributes_to_span(user_context: UserContext):
    current_span = trace.get_current_span()
    
    if current_span.is_recording():
        current_span.set_attribute("user.id", user_context.user_id)
        current_span.set_attribute("user.role", user_context.role)
        current_span.set_attribute("user.scope", user_context.scope)
```

### Using in Your Code

```python
# Create user context
user = UserContext(
    user_id="user_12345",
    role="end_user",
    scope="read:content generate:text"
)

# Create span and add user attributes
with tracer.start_as_current_span("my_operation") as span:
    add_user_attributes_to_span(user)
    # ... your code here
```

## Project Files Reference

| File | Purpose |
|------|---------|
| `demo_user_tracking.py` | Simulated demo - no credentials needed |
| `azure_openai_with_user_tracking.py` | Real Azure OpenAI integration |
| `flask_app_example.py` | Web API with user tracking |
| `test_flask_api.ps1` | PowerShell test script for Flask API |
| `test_flask_api.sh` | Bash test script for Flask API |
| `QUICK_REFERENCE.md` | Comprehensive reference guide |
| `README.md` | Full documentation |

## Common Issues

### Issue: `uv: command not found`

**Solution:** Install uv first:
```bash
# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Linux/Mac
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Issue: Azure OpenAI authentication error

**Solution:** Ensure you are signed in to Azure:
```bash
az login
```
Or set service principal environment variables:
```
AZURE_CLIENT_ID=...
AZURE_TENANT_ID=...
AZURE_CLIENT_SECRET=...
```
Also verify `AZURE_OPENAI_ENDPOINT` is correct (include `https://`).

### Issue: Flask server port already in use

**Solution:** Change the port in `flask_app_example.py`:
```python
app.run(debug=False, host='0.0.0.0', port=5001)  # Changed from 5000
```

## What to Explore Next

1. **Modify user contexts** - Edit the user IDs, roles, and scopes in the examples
2. **Add custom attributes** - Add more attributes to spans in your own code
3. **Try different exporters** - Replace ConsoleSpanExporter with OTLP
4. **Integrate with your app** - Copy the patterns into your own application
5. **Set up a backend** - Connect to Jaeger, Tempo, or Azure Monitor

## Learning Resources

- 📚 [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Detailed reference guide
- 📖 [OpenTelemetry Python Docs](https://opentelemetry.io/docs/languages/python/)
- 🔗 [OpenTelemetry Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/)
- 🎥 [Azure OpenAI Documentation](https://learn.microsoft.com/en-us/azure/ai-services/openai/)

## Questions?

Check the code comments in each example file - they explain the concepts in detail!
