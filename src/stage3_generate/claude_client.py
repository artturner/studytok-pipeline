"""Claude API client with caching and retry logic"""

import hashlib
import json
import time
from pathlib import Path
from typing import Optional

from anthropic import Anthropic, RateLimitError, APIError
from diskcache import Cache
from loguru import logger
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)


class ClaudeClient:
    """
    Wrapper for Anthropic Claude API with resilience features:
    - Disk-based caching to avoid redundant API calls
    - Exponential backoff retry for rate limits
    - Token usage tracking
    - Rate limiting awareness
    """

    def __init__(
        self,
        api_key: str,
        model: str = "claude-3-5-sonnet-20241022",
        cache_dir: Optional[Path] = None,
        rate_limit_rpm: int = 50,
        rate_limit_tpm: int = 40000
    ):
        """
        Initialize Claude client.

        Args:
            api_key: Anthropic API key
            model: Model name to use
            cache_dir: Directory for disk cache (default: data/cache)
            rate_limit_rpm: Requests per minute limit
            rate_limit_tpm: Tokens per minute limit
        """
        self.client = Anthropic(api_key=api_key)
        self.model = model

        # Setup cache
        if cache_dir is None:
            cache_dir = Path("data/cache")
        cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache = Cache(str(cache_dir))

        # Rate limiting
        self.rate_limit_rpm = rate_limit_rpm
        self.rate_limit_tpm = rate_limit_tpm
        self.last_request_time = 0
        self.min_request_interval = 60.0 / rate_limit_rpm  # seconds

        # Statistics
        self.total_tokens = 0
        self.cache_hits = 0
        self.cache_misses = 0
        self.api_calls = 0

        logger.info(f"Initialized Claude client with model: {model}")
        logger.info(f"Cache directory: {cache_dir}")
        logger.info(f"Rate limits: {rate_limit_rpm} RPM, {rate_limit_tpm} TPM")

    def _cache_key(self, prompt: str, system: str, temperature: float) -> str:
        """
        Generate cache key from prompt parameters.

        Args:
            prompt: User prompt
            system: System prompt
            temperature: Temperature setting

        Returns:
            SHA256 hash as cache key
        """
        data = f"{prompt}|{system}|{temperature}|{self.model}"
        return hashlib.sha256(data.encode()).hexdigest()

    def _respect_rate_limit(self):
        """
        Ensure we don't exceed rate limits by spacing out requests.
        """
        current_time = time.time()
        time_since_last = current_time - self.last_request_time

        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            logger.debug(f"Rate limiting: sleeping {sleep_time:.2f}s")
            time.sleep(sleep_time)

        self.last_request_time = time.time()

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=4, max=60),
        retry=retry_if_exception_type((RateLimitError, APIError))
    )
    def generate(
        self,
        prompt: str,
        system: str = "",
        max_tokens: int = 4096,
        temperature: float = 0.7
    ) -> str:
        """
        Generate response with caching and retry logic.

        Args:
            prompt: User prompt
            system: System prompt (optional)
            max_tokens: Maximum tokens to generate
            temperature: Temperature for generation (0.0-1.0)

        Returns:
            Generated text response

        Raises:
            APIError: If API call fails after retries
        """
        # Check cache first
        cache_key = self._cache_key(prompt, system, temperature)
        cached = self.cache.get(cache_key)

        if cached is not None:
            self.cache_hits += 1
            logger.debug(f"Cache hit: {cache_key[:8]}...")
            return cached

        self.cache_misses += 1

        # Respect rate limits
        self._respect_rate_limit()

        # Call API
        logger.debug(f"Calling Claude API (prompt length: {len(prompt)} chars)")

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system if system else None,
                messages=[{"role": "user", "content": prompt}]
            )

            response_text = message.content[0].text
            self.api_calls += 1

            # Track token usage
            input_tokens = message.usage.input_tokens
            output_tokens = message.usage.output_tokens
            self.total_tokens += input_tokens + output_tokens

            logger.debug(
                f"API call successful: {input_tokens} in + {output_tokens} out = "
                f"{input_tokens + output_tokens} tokens"
            )

            # Cache the response
            self.cache.set(cache_key, response_text)

            return response_text

        except RateLimitError as e:
            logger.warning(f"Rate limit hit, will retry: {e}")
            raise
        except APIError as e:
            logger.error(f"API error, will retry: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error calling Claude API: {e}")
            raise

    def get_stats(self) -> dict:
        """
        Get client statistics.

        Returns:
            Dict with usage statistics
        """
        return {
            'api_calls': self.api_calls,
            'total_tokens': self.total_tokens,
            'cache_hits': self.cache_hits,
            'cache_misses': self.cache_misses,
            'cache_hit_rate': self.cache_hits / (self.cache_hits + self.cache_misses)
                if (self.cache_hits + self.cache_misses) > 0 else 0.0
        }

    def clear_cache(self):
        """Clear the disk cache"""
        self.cache.clear()
        logger.info("Cleared Claude API cache")
