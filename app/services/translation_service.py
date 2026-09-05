import os

from google import genai


def translate(text, source, target):
    source = (source or "").strip()
    target = (target or "").strip()

    if not text:
        return "", "identity"

    if source.lower() == target.lower():
        return text, "identity"

    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return text, "identity_fallback"

    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

    try:
        client = genai.Client(api_key=key)

        prompt = (
            f"Translate the following text from {source} to {target}. "
            "Return only the translated text. Do not add explanations.\n\n"
            f"{text}"
        )

        response = client.interactions.create(
            model=model,
            input=prompt,
        )

        translated = (response.output_text or "").strip()

        if translated:
            return translated, "gemini"

        return text, "identity_fallback"

    except Exception as exc:
        print(f"Translation error: {type(exc).__name__}: {exc}")
        return text, "identity_fallback"
