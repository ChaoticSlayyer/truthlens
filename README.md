# TruthLens — final patched build

A Python/Streamlit science-project prototype for:
1. Google-grounded fact checking of a submitted news report.
2. A separate assessment of observable indicators of a possible influence operation.

## Important patch

The app explicitly uses:
    genai.Client(api_key=...)

This matches the standalone authentication test that successfully returned `TEST`.

One analysis uses **2 Gemini calls**:
- one fact-check call
- one independent influence-analysis call

There is no third/fourth Gemini adjudication call.

## Install

```bash
python3 -m pip install --upgrade -r requirements.txt
```

Create `.env` beside `app.py`:

```text
GEMINI_API_KEY=your_key
GEMINI_MODEL=gemini-3.8-flash
```

Run:

```bash
python3 -m streamlit run app.py
```

## Notes

Gemini 3.8 Flash is a current stable Gemini API model and supports Search grounding
and structured outputs. The model ID is configurable through `.env`.

The UI intentionally shows concise, externally checkable reasons rather than private
model chain-of-thought.

A possible influence operation is not established simply because a report is false;
proving intent or coordination requires additional evidence.
