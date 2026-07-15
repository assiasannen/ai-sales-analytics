from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import argparse

from ai.config import AIConfigurationError, get_ai_settings
from ai.providers.factory import get_ai_provider


def main() -> int:
    """Validate AI provider configuration or run an explicit live smoke test."""
    parser = argparse.ArgumentParser(description="Test the configured AI provider.")
    parser.add_argument("--live", action="store_true", help="Perform a real provider call.")
    args = parser.parse_args()

    settings = get_ai_settings()
    provider_name = settings.ai_provider
    try:
        settings.validate_for_provider(provider_name)
    except AIConfigurationError as exc:
        print(f"Configuration error: {exc}")
        return 1

    model = settings.gemini_model if provider_name == "gemini" else settings.grok_model
    print(f"Provider: {provider_name}")
    print(f"Model: {model}")
    if not args.live:
        print("Configuration validated. No live AI call was made. Use --live to call the provider.")
        return 0

    provider = get_ai_provider(provider_name)
    response = provider.generate(
        "Return a short JSON object with keys executive_summary and confidence.",
        system_prompt="Return only JSON. Do not include secrets.",
    )
    print(f"Latency ms: {response.latency_ms:.2f}" if response.latency_ms else "Latency ms: unknown")
    print(response.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
