# Computer Troubleshooting Expert System

A local, rule-based web app that guides users through common computer problems and returns a diagnosis with practical next steps. It uses a declarative IF-THEN knowledge base and forward-chaining inference.

## Features

- Guided yes/no diagnosis for performance, power, internet, freezing, and display issues
- Branching questions that skip checks that do not apply
- Rule-priority conflict resolution and clear recommendations
- Flask API with validation for unsupported categories and malformed answers
- Responsive interface served locally

## Requirements

- Python 3.9 or later
- pip

## Run locally

From this folder, install the dependencies and start the app:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python expert_system_server.py
```

Open <http://127.0.0.1:5000> in your browser. The server listens on localhost only. Stop it with `Ctrl+C`.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## API

`POST /api/diagnose` accepts a JSON object with a `problemId` (`"1"` through `"5"`) and an `answers` object whose values are `"yes"` or `"no"`.

```json
{
  "problemId": "1",
  "answers": {
    "slow": "yes",
    "task_manager": "yes",
    "usage": "yes"
  }
}
```

`GET /api/rules` returns the knowledge base. Optionally pass `?problem_id=1` to filter by category.

## Safety note

Recommendations are general troubleshooting guidance, not a substitute for professional hardware repair. Back up important data before system changes, and contact a qualified technician for electrical, battery, or internal hardware issues.
