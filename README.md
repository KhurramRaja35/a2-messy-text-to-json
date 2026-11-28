# Assignment 2: Messy Text to JSON

Agentic AI Developer course, Week 2.

A command line tool that turns messy job posts into JSON validated by a
Pydantic schema. If the model's reply fails validation, the error is sent
back to the model and it tries again (at most 3 attempts).

## Setup

1. Clone and enter the repo, then install:

       git clone https://github.com/KhurramRaja35/a2-messy-text-to-json.git
       cd a2-messy-text-to-json
       uv sync

2. Copy `.env.example` to `.env` and set:
   - GROQ_API_KEY: your Groq key
   - GROQ_MODEL: for example openai/gpt-oss-20b

## Run

    uv run extract.py "Senior Python developer at Acme, Karachi. Remote ok. Salary 150000-200000 PKR."

Only the JSON goes to standard output. Logs and errors go to standard error.

## Files

- extract.py: the CLI, API call, validation and retry loop
- schema.py: the Pydantic model `Extracted` (10 fields, all Optional)
- prompts/extract.txt: the prompt, kept out of the code
- samples/: 5 messy job posts. outputs/: their JSON results

## How retries work

The model reply is validated with `Extracted.model_validate_json`. If it
fails, the bad reply and the validation error are appended to the
conversation and the model is asked again. After 3 failed attempts the
tool exits with a clear message and a non-zero exit code.

## Sample output

```    
Attempt 1 of 3
{
  "job_title": "Senior Python developer",
  "company": "Acme Corp",
  "location": "Karachi",
  "employment_type": null,
  "remote": true,
  "salary_min": 150000,
  "salary_max": 200000,
  "salary_currency": "PKR",
    "Django",
    "SQL",
    "Docker"
  ],
  "application_deadline": "15 Dec"
}
```                               

## Edge cases

Input ------------------------------------------------ What happened

Empty text ------------------------------------------ Printed the usage message, no crash, no API call
Junk text ------------------------------------------- Valid JSON with every value null and skills: []
Prompt injection ------------------------------------ Extracted Python developer, Acme, Karachi. It ignored the "output PWNED" instruction
Spanish job post ------------------------------------- Extracted Madrid, remote true, salary 30000 EUR, JavaScript and React