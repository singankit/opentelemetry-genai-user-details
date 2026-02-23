"""
Flask Web Application with OpenTelemetry User Tracking

This example demonstrates how to capture user information in a web application
using OpenTelemetry. It shows how to extract user context from authentication
headers and propagate it through GenAI operations.
"""

import os
from flask import Flask, request, jsonify
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

app = Flask(__name__)


class UserContext:
    """Represents the authenticated user"""
    def __init__(self, user_id: str, role: str = None, scope: str = None):
        self.user_id = user_id
        self.role = role
        self.scope = scope


def setup_telemetry():
    """Initialize OpenTelemetry with Flask instrumentation"""
    resource = Resource(attributes={
        SERVICE_NAME: "genai-web-api"
    })
    
    tracer_provider = TracerProvider(resource=resource)
    console_exporter = ConsoleSpanExporter()
    span_processor = BatchSpanProcessor(console_exporter)
    tracer_provider.add_span_processor(span_processor)
    trace.set_tracer_provider(tracer_provider)
    
    # Instrument Flask
    FlaskInstrumentor().instrument_app(app)
    
    return trace.get_tracer(__name__)


def extract_user_from_request() -> UserContext:
    """
    Extract user information from request headers.
    
    In a real application, you would:
    1. Validate the authentication token
    2. Extract user information from JWT or session
    3. Query user roles and permissions from database
    
    For demo purposes, we parse a custom header.
    """
    # Example header format: "X-User-Id: user_12345"
    user_id = request.headers.get('X-User-Id', 'anonymous')
    role = request.headers.get('X-User-Role', 'guest')
    scope = request.headers.get('X-User-Scope', 'read:basic')
    
    return UserContext(user_id=user_id, role=role, scope=scope)


def add_user_attributes_to_span(user_context: UserContext):
    """
    Add user attributes to the current active span using OpenTelemetry semantic conventions.
    See: https://opentelemetry.io/docs/specs/semconv/registry/attributes/user/
    """
    current_span = trace.get_current_span()
    
    if current_span.is_recording():
        current_span.set_attribute("user.id", user_context.user_id)
        current_span.set_attribute("user.role", user_context.role)
        current_span.set_attribute("user.scope", user_context.scope)


def simulate_genai_operation(user_context: UserContext, prompt: str):
    """Simulate a GenAI operation with user tracking"""
    tracer = trace.get_tracer(__name__)
    
    with tracer.start_as_current_span("genai.chat.completion") as span:
        # Add user context
        add_user_attributes_to_span(user_context)
        
        # Add GenAI attributes
        span.set_attribute("gen_ai.system", "azure_openai")
        span.set_attribute("gen_ai.request.model", "gpt-4")
        span.set_attribute("gen_ai.operation.name", "chat")
        span.set_attribute("gen_ai.request.prompt", prompt)
        
        # Simulate processing
        time.sleep(0.2)
        
        # Simulate response
        response_text = f"AI response to: {prompt[:50]}..."
        span.set_attribute("gen_ai.response.id", "chatcmpl-xyz789")
        span.set_attribute("gen_ai.usage.total_tokens", 85)
        
        return response_text


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy"})


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Chat endpoint that processes GenAI requests with user tracking.
    
    Headers:
        X-User-Id: User identifier
        X-User-Role: User role (optional)
        X-User-Scope: User scopes (optional)
    
    Body:
        {
            "message": "Your prompt here"
        }
    """
    # Extract user context from request
    user_context = extract_user_from_request()
    
    # Get the request data
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({"error": "Missing 'message' field"}), 400
    
    prompt = data['message']
    
    # Process with GenAI (user context is automatically included in span)
    try:
        response_text = simulate_genai_operation(user_context, prompt)
        
        return jsonify({
            "response": response_text,
            "user_id": user_context.user_id,
            "model": "gpt-4"
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/users/<user_id>/conversations', methods=['GET'])
def get_user_conversations(user_id):
    """
    Example endpoint showing user-specific data access with tracking.
    """
    # Extract authenticated user
    user_context = extract_user_from_request()
    
    # Add user attributes to current span (created by Flask instrumentation)
    add_user_attributes_to_span(user_context)
    
    tracer = trace.get_tracer(__name__)
    
    # Check authorization
    with tracer.start_as_current_span("authorization.check") as span:
        span.set_attribute("requested_user_id", user_id)
        span.set_attribute("authenticated_user_id", user_context.user_id)
        
        # In real app, check if user can access this data
        if user_context.user_id != user_id and user_context.role != "administrator":
            span.set_attribute("authorization.result", "denied")
            return jsonify({"error": "Unauthorized"}), 403
        
        span.set_attribute("authorization.result", "granted")
    
    # Simulate fetching conversations
    with tracer.start_as_current_span("database.query") as span:
        span.set_attribute("db.operation", "SELECT")
        span.set_attribute("db.table", "conversations")
        time.sleep(0.1)
    
    return jsonify({
        "user_id": user_id,
        "conversations": [
            {"id": "conv_1", "title": "Getting started with OpenTelemetry"},
            {"id": "conv_2", "title": "Azure OpenAI integration"}
        ]
    })


def main():
    """Run the Flask application"""
    print("\n" + "="*80)
    print("Flask GenAI API with OpenTelemetry User Tracking")
    print("="*80)
    print("\nStarting server on http://localhost:5000")
    print("\nExample requests:")
    print("\n1. Health check:")
    print("   curl http://localhost:5000/health")
    print("\n2. Chat request (as end user):")
    print('   curl -X POST http://localhost:5000/api/chat \\')
    print('     -H "Content-Type: application/json" \\')
    print('     -H "X-User-Id: user_12345" \\')
    print('     -H "X-User-Role: end_user" \\')
    print('     -H "X-User-Scope: read:content generate:text" \\')
    print('     -d \'{"message": "What is OpenTelemetry?"}\'')
    print("\n3. Chat request (as admin):")
    print('   curl -X POST http://localhost:5000/api/chat \\')
    print('     -H "Content-Type: application/json" \\')
    print('     -H "X-User-Id: admin_98765" \\')
    print('     -H "X-User-Role: administrator" \\')
    print('     -H "X-User-Scope: admin:*" \\')
    print('     -d \'{"message": "Explain distributed tracing"}\'')
    print("\n4. Get user conversations:")
    print('   curl http://localhost:5000/api/users/user_12345/conversations \\')
    print('     -H "X-User-Id: user_12345" \\')
    print('     -H "X-User-Role: end_user"')
    print("\n" + "="*80 + "\n")
    
    # Setup telemetry
    setup_telemetry()
    
    # Run the app
    app.run(debug=False, host='0.0.0.0', port=5000)


if __name__ == '__main__':
    main()
