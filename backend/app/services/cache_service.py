"""
NCD INAI - Cache Service

Simple in-memory caching for AI responses and generated content.
Reduces duplicate AI calls and speeds up repeat generations.
"""

import hashlib
import json
import logging
from typing import Any, Dict, Optional, Callable
from datetime import datetime, timedelta
from functools import wraps

logger = logging.getLogger(__name__)


class CacheService:
    """In-memory cache service for AI responses and generated content."""
    
    def __init__(self, default_ttl_minutes: int = 60):
        """
        Initialize cache service.
        
        Args:
            default_ttl_minutes: Default time-to-live for cache entries in minutes
        """
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._default_ttl = timedelta(minutes=default_ttl_minutes)
        logger.info(f"✅ Cache service initialized with TTL={default_ttl_minutes}min")
    
    def _generate_cache_key(self, prefix: str, *args, **kwargs) -> str:
        """
        Generate cache key from arguments.
        
        Args:
            prefix: Key prefix (e.g., 'blueprint', 'code', 'page')
            *args: Positional arguments
            **kwargs: Keyword arguments
        
        Returns:
            Hashed cache key
        """
        # Convert args and kwargs to a stable string representation
        key_data = {
            'args': args,
            'kwargs': sorted(kwargs.items())
        }
        key_string = json.dumps(key_data, sort_keys=True, default=str)
        hash_value = hashlib.md5(key_string.encode()).hexdigest()
        return f"{prefix}:{hash_value}"
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
        
        Returns:
            Cached value or None if not found/expired
        """
        if key not in self._cache:
            logger.debug(f"❌ Cache miss: {key}")
            return None
        
        entry = self._cache[key]
        
        # Check expiration
        if datetime.now() > entry['expires_at']:
            logger.debug(f"⏰ Cache expired: {key}")
            del self._cache[key]
            return None
        
        logger.info(f"✅ Cache hit: {key}")
        return entry['value']
    
    def set(
        self,
        key: str,
        value: Any,
        ttl_minutes: Optional[int] = None
    ) -> None:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl_minutes: Time-to-live in minutes (None = use default)
        """
        ttl = timedelta(minutes=ttl_minutes) if ttl_minutes else self._default_ttl
        expires_at = datetime.now() + ttl
        
        self._cache[key] = {
            'value': value,
            'expires_at': expires_at,
            'created_at': datetime.now()
        }
        logger.debug(f"💾 Cached: {key} (expires in {ttl.total_seconds()/60:.1f}min)")
    
    def clear(self) -> None:
        """Clear all cache entries."""
        count = len(self._cache)
        self._cache.clear()
        logger.info(f"🗑️ Cleared {count} cache entries")
    
    def clear_expired(self) -> int:
        """
        Clear expired cache entries.
        
        Returns:
            Number of entries cleared
        """
        now = datetime.now()
        expired_keys = [
            key for key, entry in self._cache.items()
            if now > entry['expires_at']
        ]
        
        for key in expired_keys:
            del self._cache[key]
        
        if expired_keys:
            logger.info(f"🗑️ Cleared {len(expired_keys)} expired cache entries")
        
        return len(expired_keys)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        return {
            'total_entries': len(self._cache),
            'cache_keys': list(self._cache.keys())
        }
    
    async def get_or_generate(
        self,
        cache_key: str,
        generator_func: Callable,
        *args,
        ttl_minutes: Optional[int] = None,
        **kwargs
    ) -> Any:
        """
        Get value from cache or generate if not found.
        
        Args:
            cache_key: Cache key
            generator_func: Async function to call if cache miss
            *args: Arguments to pass to generator_func
            ttl_minutes: Cache TTL in minutes
            **kwargs: Keyword arguments to pass to generator_func
        
        Returns:
            Cached or freshly generated value
        """
        # Try cache first
        cached_value = self.get(cache_key)
        if cached_value is not None:
            return cached_value
        
        # Generate fresh value
        logger.info(f"🔄 Generating fresh value for: {cache_key}")
        fresh_value = await generator_func(*args, **kwargs)
        
        # Cache the result
        self.set(cache_key, fresh_value, ttl_minutes)
        
        return fresh_value


# Singleton instance
cache_service = CacheService(default_ttl_minutes=60)


def cached(prefix: str, ttl_minutes: int = 60):
    """
    Decorator for caching async function results.
    
    Args:
        prefix: Cache key prefix
        ttl_minutes: Cache time-to-live in minutes
    
    Example:
        @cached('blueprint', ttl_minutes=30)
        async def create_blueprint(domain, intent, answers):
            # ... expensive AI call
            return blueprint
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generate cache key from function args
            cache_key = cache_service._generate_cache_key(prefix, *args, **kwargs)
            
            # Try cache first
            cached_value = cache_service.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Call original function
            result = await func(*args, **kwargs)
            
            # Cache result
            cache_service.set(cache_key, result, ttl_minutes)
            
            return result
        
        return wrapper
    return decorator
