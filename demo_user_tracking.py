"""
Simplified OpenTelemetry User Tracking Demo

This example shows the OpenTelemetry user tracking concepts without requiring
actual Azure OpenAI credentials. It uses a custom SpanProcessor to automatically
inject user attributes into every span — no manual parent span wrapper needed.
"""

from opentelemetry import trace, context
from opentelemetry.sdk.trace import TracerProvider, SpanProcessor, ReadableSpan
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
import time


class UserContext:
    """Represents the current user making the request"""
    def __init__(self, user_id: str, role: str = None, scope: str = None):
        self.user_id = user_id
        self.role = role
        self.scope = scope


# Context key used to propagate the current UserContext
_USER_CONTEXT_KEY = context.create_key("user_context")


def set_user_context(user_ctx: UserContext) -> object:
    """Attach a UserContext to the current context. Returns a token to detach later."""
    return context.attach(context.set_value(_USER_CONTEXT_KEY, user_ctx))


def get_user_context() -> UserContext | None:
    """Retrieve the UserContext from the current context."""
    return context.get_value(_USER_CONTEXT_KEY)


class UserContextSpanProcessor(SpanProcessor):
    """
    SpanProcessor that reads the UserContext from the current context and
    sets user.* attributes on every span at creation time.
    """

    def on_start(self, span: ReadableSpan, parent_context=None) -> None:
        user_ctx = get_user_context()
        if user_ctx is None:
            return

        span.set_attribute("user.id", user_ctx.user_id)
        if user_ctx.role:
            span.set_attribute("user.role", user_ctx.role)
        if user_ctx.scope:
            span.set_attribute("user.scope", user_ctx.scope)

    def on_end(self, span: ReadableSpan) -> None:
        pass

    def shutdown(self) -> None:
        pass

    def force_flush(self, timeout_millis: int = 30000) -> bool:
        return True


def setup_telemetry():
    """Initialize OpenTelemetry with UserContextSpanProcessor"""
    resource = Resource(attributes={
        SERVICE_NAME: "genai-demo-service"
    })

    tracer_provider = TracerProvider(resource=resource)
    tracer_provider.add_span_processor(UserContextSpanProcessor())
    tracer_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
    trace.set_tracer_provider(tracer_provider)

    return trace.get_tracer(__name__)


def simulate_genai_request(prompt: str, tracer: trace.Tracer):
    """
    Simulate a GenAI request. User attributes are injected automatically by the
    UserContextSpanProcessor — no need to pass UserContext or call set_attribute.
    """
    with tracer.start_as_current_span("genai.chat.completion") as span:
        span.set_attribute("gen_ai.system", "azure_openai")
        span.set_attribute("gen_ai.request.model", "gpt-4")
        span.set_attribute("gen_ai.operation.name", "chat")

        with tracer.start_as_current_span("genai.request.prepare") as prep_span:
            prep_span.set_attribute("step", "tokenization")
            time.sleep(0.1)

        with tracer.start_as_current_span("genai.request.execute") as exec_span:
            exec_span.set_attribute("step", "api_call")
            time.sleep(0.2)
            exec_span.set_attribute("gen_ai.response.id", "chatcmpl-abc123")
            exec_span.set_attribute("gen_ai.usage.prompt_tokens", 25)
            exec_span.set_attribute("gen_ai.usage.completion_tokens", 50)
            exec_span.set_attribute("gen_ai.usage.total_tokens", 75)

        with tracer.start_as_current_span("genai.response.process") as proc_span:
            proc_span.set_attribute("step", "formatting")
            time.sleep(0.05)

        return "Simulated AI response"


def main():
    """Demonstrate user tracking in GenAI operations using SpanProcessor"""

    print("\n" + "="*80)
    print("OpenTelemetry User Tracking Demo (SpanProcessor approach)")
    print("="*80 + "\n")

    tracer = setup_telemetry()

    # --- Example 1: End User ---
    print("Example 1: End User Request\n")
    token = set_user_context(UserContext(
        user_id="user_12345", role="end_user", scope="read:content generate:text"
    ))
    try:
        response1 = simulate_genai_request(prompt="What is OpenTelemetry?", tracer=tracer)
        print(f"Response: {response1}\n")
    finally:
        context.detach(token)

    time.sleep(1)

    # --- Example 2: Administrator ---
    print("\n" + "="*80)
    print("Example 2: Administrator Request\n")
    token = set_user_context(UserContext(
        user_id="admin_98765", role="administrator", scope="read:* write:* admin:*"
    ))
    try:
        response2 = simulate_genai_request(prompt="Explain distributed tracing", tracer=tracer)
        print(f"Response: {response2}\n")
    finally:
        context.detach(token)

    time.sleep(1)

    # --- Example 3: Service Account ---
    print("\n" + "="*80)
    print("Example 3: Service Account Request\n")
    token = set_user_context(UserContext(
        user_id="service_ai_bot", role="service", scope="api:generate"
    ))
    try:
        response3 = simulate_genai_request(prompt="Summarize benefits of AI", tracer=tracer)
        print(f"Response: {response3}\n")
    finally:
        context.detach(token)

    time.sleep(2)

    print("\n" + "="*80)
    print("Demo completed! Notice user.* attributes on ALL spans (parent and child).")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
