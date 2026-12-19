import os
import httpx


async def forward_to_llm(prompt: str, provider: str, model: str) -> str:
    provider = provider.lower().strip()

    async with httpx.AsyncClient(timeout=45.0) as client:
        # 1. Local Ollama (free, private, runs on your PC)
        if provider == "ollama":
            base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
            target_model = model or os.getenv("OLLAMA_MODEL", "llama3.2")
            resp = await client.post(
                f"{base_url}/api/generate",
                json={"model": target_model, "prompt": prompt, "stream": False},
            )
            resp.raise_for_status()
            return resp.json().get("response", "").strip()

        # 2. OpenAI API
        if provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY", "")
            if not api_key:
                raise ValueError("OPENAI_API_KEY is not set in backend/.env")
            target_model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": target_model,
                    "messages": [{"role": "user", "content": prompt}],
                },
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"].strip()

        # 3. Google Gemini API
        if provider == "gemini":
            api_key = os.getenv("GEMINI_API_KEY", "")
            if not api_key:
                raise ValueError("GEMINI_API_KEY is not set in backend/.env")
            target_model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{target_model}:generateContent?key={api_key}"
            resp = await client.post(
                url,
                json={"contents": [{"parts": [{"text": prompt}]}]},
            )
            resp.raise_for_status()
            return resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()

        raise ValueError(f"Unsupported provider: {provider}. Use 'ollama', 'openai', or 'gemini'.")
