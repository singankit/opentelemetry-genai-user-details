# Migration Notes

## User Attribute Changes (v0.2.0)

### Update: Using Current OpenTelemetry Semantic Conventions

This project has been updated to use the current OpenTelemetry semantic conventions for user attributes, following the official specification at:
https://opentelemetry.io/docs/specs/semconv/registry/attributes/user/

### Changed Attributes

| Old Attribute (deprecated) | New Attribute (current) | Status |
|---------------------------|------------------------|---------|
| `enduser.id` | `user.id` | ✅ Updated |
| `enduser.role` | `user.role` | ✅ Updated |
| `enduser.scope` | `user.scope` | ✅ Updated |

### Why This Change?

The OpenTelemetry project has migrated from the `enduser.*` namespace to `user.*` namespace for user attributes. The `enduser.*` attributes were part of the older semantic conventions and have been superseded by the more concise `user.*` attributes.

### What Changed in the Code

**Before (deprecated):**
```python
current_span.set_attribute("enduser.id", user_context.user_id)
current_span.set_attribute("enduser.role", user_context.role)
current_span.set_attribute("enduser.scope", user_context.scope)
```

**After (current):**
```python
current_span.set_attribute("user.id", user_context.user_id)
current_span.set_attribute("user.role", user_context.role)
current_span.set_attribute("user.scope", user_context.scope)
```

### Migration Guide

If you have existing code using `enduser.*` attributes, update them to `user.*`:

1. **Find and replace** in your codebase:
   - `enduser.id` → `user.id`
   - `enduser.role` → `user.role`
   - `enduser.scope` → `user.scope`

2. **Update queries** in your observability backend:
   - Change any dashboards, alerts, or queries that reference `enduser.*` to use `user.*`

3. **Test** your instrumentation to ensure user attributes appear correctly

### Backward Compatibility

If you need to support both old and new attribute names during a transition period, you can set both:

```python
# Transitional approach (not recommended long-term)
current_span.set_attribute("user.id", user_context.user_id)
current_span.set_attribute("enduser.id", user_context.user_id)  # For backward compatibility
```

However, we recommend migrating fully to `user.*` attributes as soon as possible.

### Additional User Attributes

The current OpenTelemetry specification defines additional user attributes beyond what this project uses:

| Attribute | Description |
|-----------|-------------|
| `user.id` | User identifier |
| `user.email` | User's email address |
| `user.name` | User's full name |
| `user.roles` | Array of user roles |
| `user.hash` | Hash of user identifier (for privacy) |

You can extend the `UserContext` class and `add_user_attributes_to_span()` function to include these additional attributes as needed:

```python
class UserContext:
    def __init__(self, user_id: str, role: str = None, scope: str = None, 
                 email: str = None, name: str = None):
        self.user_id = user_id
        self.role = role
        self.scope = scope
        self.email = email
        self.name = name

def add_user_attributes_to_span(user_context: UserContext):
    current_span = trace.get_current_span()
    
    if current_span.is_recording():
        current_span.set_attribute("user.id", user_context.user_id)
        
        if user_context.role:
            current_span.set_attribute("user.role", user_context.role)
        
        if user_context.scope:
            current_span.set_attribute("user.scope", user_context.scope)
        
        if user_context.email:
            current_span.set_attribute("user.email", user_context.email)
        
        if user_context.name:
            current_span.set_attribute("user.name", user_context.name)
```

### References

- [OpenTelemetry User Attributes Specification](https://opentelemetry.io/docs/specs/semconv/registry/attributes/user/)
- [OpenTelemetry Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/)
- [OpenTelemetry Python SDK](https://opentelemetry.io/docs/languages/python/)

### Version History

- **v0.2.0** (2026-02-23): Updated to use `user.*` attributes per current OpenTelemetry specification
- **v0.1.0**: Initial release with `enduser.*` attributes
