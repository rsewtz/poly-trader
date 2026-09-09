"""Errors safe to present at the application boundary."""


class ProviderError(Exception):
    """A public data request failed or returned an unusable response."""


class NormalizationError(ProviderError):
    """A source record cannot be mapped without ambiguity."""
