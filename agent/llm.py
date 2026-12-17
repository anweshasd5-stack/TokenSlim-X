import os
import time

from dotenv import load_dotenv
from openai import OpenAI, APIError, APIConnectionError, RateLimitError

load_dotenv()


class LLM:
    """OpenAI-compatible LLM wrapper with retries, 429 backoff, and fallback."""

    MAX_ATTEMPTS = 3
    RETRYABLE_STATUS_CODES = {408, 409, 500, 502, 503, 504}

    def __init__(self, model=None, base_url=None, api_key=None):
        self.api_key = api_key or os.environ.get("LLM_API_KEY") or "ollama"
        self.model = model or os.environ.get("LLM_MODEL")
        if not self.model:
            raise ValueError("LLM_MODEL is missing from .env")

        self.base_url = base_url or os.environ.get("LLM_BASE_URL") or None
        self.fallback_model = os.environ.get("LLM_FALLBACK_MODEL") or None
        self.fallback_base_url = os.environ.get("LLM_FALLBACK_BASE_URL") or self.base_url
        self.fallback_api_key = os.environ.get("LLM_FALLBACK_API_KEY") or self.api_key
        self.timeout = float(os.environ.get("LLM_TIMEOUT", "90"))

        self.client = self._build_client(self.api_key, self.base_url)

        # Token Economy Engine tracking
        self.prompt_tokens = 0
        self.completion_tokens = 0

        # Request tracking
        self.calls = 0
        self.attempts = 0
        self.failed_calls = 0
        self.retries = 0
        self.last_error = None
        self.history = []  # Time Machine event log

    def _build_client(self, api_key, base_url):
        return OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=self.timeout,
            max_retries=0,
        )

    def _chat_with_client(self, client, model, messages):
        for attempt in range(self.MAX_ATTEMPTS):
            self.attempts += 1
            call_start = time.perf_counter()

            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=0,
                )

                latency = round(time.perf_counter() - call_start, 3)
                self.calls += 1
                self.last_error = None

                usage = response.usage
                p_tok = (usage.prompt_tokens or 0) if usage else 0
                c_tok = (usage.completion_tokens or 0) if usage else 0
                self.prompt_tokens += p_tok
                self.completion_tokens += c_tok

                self.history.append({
                    "model": model,
                    "prompt_tokens": p_tok,
                    "completion_tokens": c_tok,
                    "total_tokens": p_tok + c_tok,
                    "latency_seconds": latency,
                    "attempt": attempt + 1,
                    "status": "ok",
                })

                return response.choices[0].message.content or ""

            except (RateLimitError, APIError, APIConnectionError) as error:
                status = getattr(error, "status_code", None)
                is_rate_limit = isinstance(error, RateLimitError) or status == 429
                retryable = (
                    is_rate_limit
                    or isinstance(error, APIConnectionError)
                    or status in self.RETRYABLE_STATUS_CODES
                )

                if not retryable or attempt == self.MAX_ATTEMPTS - 1:
                    self.failed_calls += 1
                    self.last_error = str(error)
                    self.history.append({
                        "model": model,
                        "status": "error",
                        "error_type": type(error).__name__,
                        "error": str(error)[:200],
                        "attempt": attempt + 1,
                    })
                    raise

                self.retries += 1
                wait_seconds = 5 * (2 ** attempt) if is_rate_limit else (2 ** attempt)
                print(
                    f"[LLM] {model} temporary failure ({status or type(error).__name__}). "
                    f"Retrying in {wait_seconds}s..."
                )
                time.sleep(wait_seconds)

        raise RuntimeError("LLM request ended unexpectedly.")

    def chat(self, messages, model_override=None):
        active_model = model_override or self.model
        try:
            return self._chat_with_client(self.client, active_model, messages)
        except Exception as primary_error:
            if self.fallback_model and active_model != self.fallback_model:
                print(f"[LLM] Switching to fallback model: {self.fallback_model}")
                fb_client = self._build_client(self.fallback_api_key, self.fallback_base_url)
                return self._chat_with_client(fb_client, self.fallback_model, messages)
            raise primary_error

    @property
    def total_tokens(self):
        return self.prompt_tokens + self.completion_tokens