"""Optional OpenAI helper script using environment-based configuration."""

import os


def get_openai_api_key() -> str:
    """Read the OpenAI API key from the environment instead of hardcoding secrets."""
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable is not set.")
    return api_key


if __name__ == "__main__":
    try:
        key = get_openai_api_key()
        print(f"OPENAI_API_KEY loaded (length={len(key)}).")
    except RuntimeError as exc:
        print(exc)
