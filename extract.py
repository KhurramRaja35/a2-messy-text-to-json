import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from pydantic import ValidationError

from schema import Extracted

load_dotenv()

MAX_ATTEMPTS = 3
PROMPT_FILE = Path(__file__).parent / "prompts" / "extract.txt"


def log(message):
    """Logs go to standard error so standard output stays pure JSON."""
    print(message, file=sys.stderr)


def get_env(name):
    value = os.getenv(name)
    if not value:
        log(f"Missing {name}. Add it to your .env file (see .env.example).")
        sys.exit(1)
    return value


def load_prompt():
    template = PROMPT_FILE.read_text(encoding="utf-8")
    schema = json.dumps(Extracted.model_json_schema(), indent=2)
    return template.replace("{schema}", schema)


def clean(text):
    """Remove code fences if the model added them anyway."""
    text = (text or "").strip()
    if text.startswith("```"):
        text = text.strip("`").strip()
        if text.lower().startswith("json"):
            text = text[4:].strip()
    return text


def ask(client, model, messages):
    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"},
        temperature=0,
    )
    return resp.choices[0].message.content


def extract(text):
    get_env("GROQ_API_KEY")
    model = get_env("GROQ_MODEL")
    client = Groq()

    messages = [
        {"role": "system", "content": load_prompt()},
        {"role": "user", "content": f"<text>\n{text}\n</text>"},
    ]

    for attempt in range(1, MAX_ATTEMPTS + 1):
        log(f"Attempt {attempt} of {MAX_ATTEMPTS}")
        try:
            reply = clean(ask(client, model, messages))
        except Exception as error:
            log(f"API error: {error}")
            sys.exit(1)

        try:
            return Extracted.model_validate_json(reply)
        except ValidationError as error:
            log(f"Validation failed on attempt {attempt}:\n{error}")
            messages.append({"role": "assistant", "content": reply})
            messages.append({
                "role": "user",
                "content": f"Your JSON failed validation with this error:\n{error}\n"
                           "Return corrected JSON only.",
            })

    log(f"Could not get valid JSON after {MAX_ATTEMPTS} attempts. Giving up.")
    sys.exit(1)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    if len(sys.argv) < 2:
        log('Usage: uv run extract.py "your messy text here"')
        sys.exit(1)

    text = sys.argv[1]
    if not text.strip():
        log("The text is empty. Give me some text to extract from.")
        sys.exit(1)

    result = extract(text)
    print(result.model_dump_json(indent=2))  # the ONLY thing on standard output


if __name__ == "__main__":
    main()