# ShieldLLM — AI-Powered LLM Firewall

![Version](https://img.shields.io/badge/version-2.0.0-green?style=flat-square)
![MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)
![Python](https://img.shields.io/badge/python-3.10%2B-blue?style=flat-square&logo=python)
![React](https://img.shields.io/badge/react-18-blue?style=flat-square&logo=react)

**ShieldLLM** is an AI-powered firewall proxy that sits between your application and any LLM provider. It inspects prompts before they reach the model, blocking prompt injections, jailbreaks, and PII leaks — then sanitizes safe traffic and forwards it to Ollama, OpenAI, or Gemini.

## How It Works

**Stage 1 — Pattern Detection (Always On):** Unicode normalization strips homoglyph and zero-width evasion tricks, base64 blobs are decoded and scanned, regex rules flag system overrides ("ignore previous instructions"), jailbreak personas (DAN, developer mode), prompt leaks, and tool hijacking (curl, rm, bash). PII patterns redact emails, phone numbers, and API keys before forwarding.

**Stage 2 — ML Semantic Analysis (Optional):** A DeBERTa prompt-injection classifier (`protectai/deberta-v3-base-prompt-injection-v2`) catches injections that regex misses. Risk threshold is configurable (default 0.55).

**Outbound Scanning:** LLM responses are scanned too — accidental PII or keys echoed by the model get redacted before reaching your app.

## Features

- Two-stage guardrail pipeline (regex + optional ML)
- Multi-provider proxy: Ollama (local/private), OpenAI, Gemini
- Outbound leak scanner on LLM responses
- SQLite persistent audit log with every request, threat, and latency
- Live WebSocket log streaming
- React + Tailwind SOC dashboard with attack templates, stats, and live table

## Quick Start

```bash
cp .env.example .env
docker-compose up --build
```

Dashboard: `http://localhost` · API: `http://localhost/v1/proxy/chat`

**Ollama (recommended, keeps data local):**
```bash
docker-compose up -d ollama
curl http://localhost:11434/api/generate -d '{"model":"llama3.2","prompt":"hello"}'
docker-compose up shield-llm
```

**Without Docker:** `cd backend && pip install -r requirements.txt && uvicorn main:app --reload` then `cd frontend && npm install && npm run dev`.

## API

| Endpoint | Description |
|----------|-------------|
| `POST /v1/proxy/chat` | Inspect + forward prompt to LLM |
| `GET /healthz` | Health & ML classifier status |
| `GET /v1/logs` | Last 50 audit entries |
| `WS /ws/logs` | Live audit stream |

Request: `{"prompt": "...", "provider": "ollama|openai|gemini", "model": "..."}`

## Test It

Dashboard ships attack templates: System Override, DAN Jailbreak, PII Leak, and a Safe Query — watch the live log block them in real time.

## License

MIT — free for any use. Your AI shouldn't be your weakest link.