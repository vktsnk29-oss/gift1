from __future__ import annotations
from tenacity import retry, wait_exponential_jitter, stop_after_attempt, retry_if_exception_type
from telegram.error import RetryAfter, TimedOut, NetworkError

# Backoff wrapper for Bot API calls
def backoff():
    return retry(
        retry=retry_if_exception_type((RetryAfter, TimedOut, NetworkError)),
        wait=wait_exponential_jitter(initial=0.5, max=8.0),
        stop=stop_after_attempt(5),
        reraise=True,
    )
