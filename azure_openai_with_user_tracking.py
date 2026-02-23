"""
Azure OpenAI with OpenTelemetry User Tracking Demo

This example demonstrates how to capture user information in OpenTelemetry spans
when making calls to Azure OpenAI API. User identity is extracted directly from
the Azure credential (DefaultAzureCredential) by decoding the access token's
JWT claims, so no hardcoded user info is needed.

A custom SpanProcessor automatically injects user attributes into every span
created by OpenAIInstrumentor — no manual parent span wrapper required.

User attributes follow the OpenTelemetry semantic conventions:
  https://opentelemetry.io/docs/specs/semconv/registry/attributes/user/
"""

import os
import json
import base64
from dotenv import load_dotenv
from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from opentelemetry import trace, context
from opentelemetry.sdk.trace import TracerProvider, SpanProcessor, ReadableSpan
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.instrumentation.openai import OpenAIInstrumentor


# ---------------------------------------------------------------------------
# User context
# ---------------------------------------------------------------------------

class UserContext:
    """User identity extracted from Azure credentials."""
    def __init__(self, user_id: str, name: str = None, email: str = None,
                 role: str = None, scope: str = None, tenant_id: str = None):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.role = role
        self.scope = scope
        self.tenant_id = tenant_id


# ---------------------------------------------------------------------------
# SpanProcessor that injects user attributes into every span
# ---------------------------------------------------------------------------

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

    This means spans created automatically by OpenAIInstrumentor (or any
    other instrumentor) will carry user attributes without any wrapper span.
    """

    def on_start(self, span: ReadableSpan, parent_context=None) -> None:
        user_ctx = get_user_context()
        if user_ctx is None:
            return

        span.set_attribute("user.id", user_ctx.user_id)
        if user_ctx.name:
            span.set_attribute("user.name", user_ctx.name)
        if user_ctx.email:
            span.set_attribute("user.email", user_ctx.email)
        if user_ctx.role:
            span.set_attribute("user.role", user_ctx.role)
        if user_ctx.scope:
            span.set_attribute("user.scope", user_ctx.scope)
        if user_ctx.tenant_id:
            span.set_attribute("azure.tenant_id", user_ctx.tenant_id)

    def on_end(self, span: ReadableSpan) -> None:
        pass

    def shutdown(self) -> None:
        pass

    def force_flush(self, timeout_millis: int = 30000) -> bool:
        return True


# ---------------------------------------------------------------------------
# Azure credential helpers
# ---------------------------------------------------------------------------

def _decode_jwt_claims(token: str) -> dict:
    """Decode the payload of a JWT without verification (claims extraction only)."""
    payload = token.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    return json.loads(base64.urlsafe_b64decode(payload))


def get_user_context_from_credential(credential: DefaultAzureCredential) -> UserContext:
    """
    Extract user information from an Azure credential by requesting a token
    for the Microsoft Graph scope and reading its JWT claims.

    Common claims used:
      - oid  : Object ID – unique, immutable user identifier in Entra ID
      - name : Display name
      - preferred_username / upn : Email / user principal name
      - roles: App roles assigned to the user
      - scp  : Delegated permission scopes
      - tid  : Tenant ID
    """
    token = credential.get_token("https://graph.microsoft.com/.default")
    claims = _decode_jwt_claims(token.token)

    user_id = claims.get("oid", claims.get("sub", "unknown"))
    name = claims.get("name")
    email = claims.get("preferred_username") or claims.get("upn")
    tenant_id = claims.get("tid")

    roles = claims.get("roles", [])
    role = roles[0] if roles else None
    scope = claims.get("scp")

    return UserContext(
        user_id=user_id, name=name, email=email,
        role=role, scope=scope, tenant_id=tenant_id,
    )


# ---------------------------------------------------------------------------
# Telemetry setup
# ---------------------------------------------------------------------------

def setup_telemetry():
    """Initialize OpenTelemetry with the UserContextSpanProcessor."""
    resource = Resource(attributes={
        SERVICE_NAME: "azure-openai-genai-service"
    })

    tracer_provider = TracerProvider(resource=resource)

    # 1) Add the user-context processor — runs on_start for every new span
    tracer_provider.add_span_processor(UserContextSpanProcessor())

    # 2) Add the console exporter (swap with OTLP in production)
    tracer_provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))

    trace.set_tracer_provider(tracer_provider)

    # Instrument OpenAI — its spans will now automatically get user attributes
    OpenAIInstrumentor().instrument()

    return trace.get_tracer(__name__)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    """
    Demonstrates user tracking with Azure OpenAI using Azure Identity.

    Required environment variables:
      AZURE_OPENAI_ENDPOINT   - Your Azure OpenAI endpoint
      AZURE_OPENAI_DEPLOYMENT - Your deployment name (e.g., gpt-4)

    Authentication is handled by DefaultAzureCredential which supports:
      - Azure CLI (az login)
      - Environment variables (AZURE_CLIENT_ID, AZURE_TENANT_ID, AZURE_CLIENT_SECRET)
      - Managed Identity
      - Visual Studio / VS Code credentials
      - And more: https://learn.microsoft.com/python/api/azure-identity/azure.identity.defaultazurecredential
    """
    load_dotenv()
    setup_telemetry()

    # --- Authenticate and extract user identity ----------------------------
    credential = DefaultAzureCredential()
    user_context = get_user_context_from_credential(credential)

    print("\n" + "=" * 80)
    print("Authenticated User (from Azure credential)")
    print("=" * 80)
    print(f"  user.id    : {user_context.user_id}")
    print(f"  user.name  : {user_context.name}")
    print(f"  user.email : {user_context.email}")
    print(f"  user.role  : {user_context.role}")
    print(f"  user.scope : {user_context.scope}")
    print(f"  tenant_id  : {user_context.tenant_id}")

    # --- Set user context — all spans created from here on get user attrs --
    token = set_user_context(user_context)

    try:
        # Create Azure OpenAI client using token-based auth
        token_provider = get_bearer_token_provider(
            credential, "https://cognitiveservices.azure.com/.default"
        )
        client = AzureOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            azure_ad_token_provider=token_provider,
            api_version="2024-02-15-preview",
        )

        # --- Call Azure OpenAI — no wrapper span needed --------------------
        print("\n" + "=" * 80)
        print("Sending Chat Completion Request")
        print("=" * 80 + "\n")

        response = client.chat.completions.create(
            model=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4"),
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "What is OpenTelemetry and how does it help with observability?"},
            ],
            temperature=0.7,
            max_tokens=150,
        )

        print(f"\nResponse: {response.choices[0].message.content}")

        print("\n" + "=" * 80)
        print("Request completed — user attributes were injected automatically!")
        print("=" * 80)

    finally:
        context.detach(token)


if __name__ == "__main__":
    main()
