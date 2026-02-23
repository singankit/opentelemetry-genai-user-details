# Update Summary - v0.2.0

## 🎯 Changes Made

### Updated to Current OpenTelemetry Semantic Conventions

All code and documentation has been updated to use the **current** OpenTelemetry user attribute conventions per the official specification:
https://opentelemetry.io/docs/specs/semconv/registry/attributes/user/

### Attribute Changes

✅ **`enduser.id`** → **`user.id`**  
✅ **`enduser.role`** → **`user.role`**  
✅ **`enduser.scope`** → **`user.scope`**

### Files Updated

#### Python Code (3 files)
- ✅ `azure_openai_with_user_tracking.py` - Updated all attribute references
- ✅ `demo_user_tracking.py` - Updated all attribute references
- ✅ `flask_app_example.py` - Updated all attribute references

#### Documentation (4 files)
- ✅ `README.md` - Updated examples and references
- ✅ `QUICK_REFERENCE.md` - Updated all code patterns and queries
- ✅ `GETTING_STARTED.md` - Updated example output
- ✅ `PROJECT_SUMMARY.md` - Updated architecture and examples

#### New Files Created
- ✅ `MIGRATION_NOTES.md` - Migration guide and version history

#### Configuration
- ✅ `pyproject.toml` - Version bumped to 0.2.0

## ✨ What This Means

### For New Users
Nothing changes - just follow the getting started guide and use the examples as-is. All code now follows the latest OpenTelemetry standards.

### For Existing Users
If you copied code from the previous version, update your attribute names from `enduser.*` to `user.*`. See [MIGRATION_NOTES.md](MIGRATION_NOTES.md) for details.

## 🧪 Verification

The demo has been tested and verified to work with the new attributes:

```bash
uv run python demo_user_tracking.py
```

Output shows the new attributes:
```json
{
    "name": "genai.chat.completion",
    "attributes": {
        "user.id": "user_12345",
        "user.role": "end_user",
        "user.scope": "read:content generate:text",
        ...
    }
}
```

## 📚 Additional Resources

- [OpenTelemetry User Attributes Spec](https://opentelemetry.io/docs/specs/semconv/registry/attributes/user/)
- [Migration Notes](MIGRATION_NOTES.md)
- [Quick Reference](QUICK_REFERENCE.md)

## 🔄 Compatibility

- ✅ **Python**: 3.12+ (unchanged)
- ✅ **OpenTelemetry SDK**: Latest (unchanged)
- ✅ **Azure OpenAI**: Compatible (unchanged)
- ⚠️ **Breaking Change**: Attribute names changed from `enduser.*` to `user.*`

## 📝 Summary

This update aligns the project with the current OpenTelemetry semantic conventions. The functionality remains the same - only the attribute names have changed to match the latest standards.

**Old**: `enduser.id`, `enduser.role`, `enduser.scope`  
**New**: `user.id`, `user.role`, `user.scope`

---

**Version**: 0.2.0  
**Date**: 2026-02-23  
**Status**: ✅ Complete and tested
