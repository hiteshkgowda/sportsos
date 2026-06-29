"""
Object storage adapter — implements StoragePort.

Handles upload sanitization (MIME-type validation, virus scanning hook,
size limits) before writing to the storage backend. Provides signed
URLs for time-limited, scope-checked access.
"""
