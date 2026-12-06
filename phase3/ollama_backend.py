"""Local Ollama text-generation client."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class OllamaGeneration:
    text: str
    model: str
    prompt_tokens: int | None
    completion_tokens: int | None
    total_duration_ms: float | None
    load_duration_ms: float | None


class OllamaBackend:
    def __init__(
        self,
        model: str = "qwen3:4b",
        base_url: str | None = None,
        timeout_sec: float = 600.0,
        temperature: float = 0.0,
        max_output_tokens: int = 1024,
    ):
        if not model.strip():
            raise ValueError("model must not be empty")
        if timeout_sec <= 0:
            raise ValueError("timeout_sec must be greater than zero")
        if temperature < 0:
            raise ValueError("temperature must not be negative")
        if max_output_tokens < 1:
            raise ValueError("max_output_tokens must be at least 1")

        configured_url = base_url or os.environ.get(
            "OLLAMA_HOST", "http://127.0.0.1:11434"
        )
        if "://" not in configured_url:
            configured_url = f"http://{configured_url}"

        self.model = model
        self.base_url = configured_url.rstrip("/")
        self.timeout_sec = timeout_sec
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens

    def generate(
        self,
        prompt: str,
        system: str | None = None,
        response_format: str | None = None,
    ) -> OllamaGeneration:
        if not prompt.strip():
            raise ValueError("prompt must not be empty")

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        body: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_output_tokens,
            },
        }
        if self.model.lower().startswith("qwen3"):
            body["think"] = False
        if response_format:
            body["format"] = response_format

        request = Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout_sec) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"Ollama returned HTTP {error.code}: {detail}"
            ) from error
        except TimeoutError as error:
            raise TimeoutError(
                f"Ollama request exceeded the {self.timeout_sec:g}-second timeout"
            ) from error
        except URLError as error:
            raise ConnectionError(
                f"Could not connect to Ollama at {self.base_url}: {error.reason}"
            ) from error
        except json.JSONDecodeError as error:
            raise RuntimeError("Ollama returned invalid JSON") from error

        message = payload.get("message")
        raw_text = message.get("content") if isinstance(message, dict) else None
        if not isinstance(raw_text, str):
            raise RuntimeError("Ollama response did not contain message content")
        if payload.get("done_reason") == "length":
            raise RuntimeError(
                "Ollama reached the output-token limit before completing the response"
            )
        if "</think>" in raw_text:
            raw_text = raw_text.rsplit("</think>", 1)[1]
        text = re.sub(r"<think>.*?(?:</think>|$)", "", raw_text, flags=re.DOTALL)
        if not text.strip():
            raise RuntimeError("Ollama response did not contain generated text")

        return OllamaGeneration(
            text=text.strip(),
            model=str(payload.get("model") or self.model),
            prompt_tokens=_optional_int(payload.get("prompt_eval_count")),
            completion_tokens=_optional_int(payload.get("eval_count")),
            total_duration_ms=_nanoseconds_to_ms(payload.get("total_duration")),
            load_duration_ms=_nanoseconds_to_ms(payload.get("load_duration")),
        )


def _optional_int(value: Any) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _nanoseconds_to_ms(value: Any) -> float | None:
    if not isinstance(value, int) or isinstance(value, bool):
        return None
    return value / 1_000_000
