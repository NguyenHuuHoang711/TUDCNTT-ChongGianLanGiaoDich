"""
Caching mechanism for model data to avoid retraining on every request.

This module provides a simple in-memory cache for the model training results
to significantly speed up dashboard loads after the first request.
"""

_CACHE = None
_CACHE_LOCK = None


def get_cached_data():
    """
    Get cached dashboard data and artifacts or compute if not cached.

    Returns:
        dict: A dict with keys 'dashboard_context' and 'artifacts'
    """
    global _CACHE
    
    if _CACHE is None:
        print("\n[Cache] Computing model data for first time (this may take 1-2 minutes)...\n")
        from .model import get_full_cache
        _CACHE = get_full_cache()
        print("\n[Cache] Model data cached successfully. Future requests will be instant.\n")
    
    return _CACHE


def clear_cache():
    """Clear the cache (useful during development)."""
    global _CACHE
    _CACHE = None
