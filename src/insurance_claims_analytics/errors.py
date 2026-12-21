"""Domain exceptions for Insurance Claims Analytics."""

class ClaimsError(Exception):
    """Base error."""

class ValidationError(ClaimsError):
    """Raised when input data is invalid."""

class NotFoundError(ClaimsError):
    """Raised when an entity does not exist."""

class DuplicateError(ClaimsError):
    """Raised when an identifier already exists."""

class InvalidTransitionError(ClaimsError):
    """Raised when a workflow transition is not allowed."""

class CoverageError(ClaimsError):
    """Raised when a claim exceeds policy coverage."""

class PersistenceError(ClaimsError):
    """Raised when saving or loading data fails."""
