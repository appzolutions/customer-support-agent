# Customer Support Agent

A Python-based customer support AI agent, built incrementally while following an
AI agent-building course. Each lesson from the course adds a new capability,
implemented as its own script under `lessons/`, with a header comment explaining
the lesson's title, goal, and key concepts.

## Structure

```
customer-support-agent/
├── README.md
├── requirements.txt
├── lessons/              # One script per course lesson
│   └── lesson_01_tool_calling.py
├── agent/                # Shared/refactored code as the project matures
└── main.py               # Entry point that ties it all together
```

## Progress

| Lesson | Topic | File |
|--------|-------|------|
| 1 | Tool Calling (Traditional) | `lessons/lesson_01_tool_calling.py` |

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key-here"
```

## Running a lesson

```bash
python lessons/lesson_01_tool_calling.py
```
