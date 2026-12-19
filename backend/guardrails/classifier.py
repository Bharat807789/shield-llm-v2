import os
from typing import Dict


class PromptInjectionClassifier:
    """Optional Stage 2 DeBERTa prompt-injection classifier."""

    def __init__(self):
        self.enabled = os.getenv("ENABLE_ML_CLASSIFIER", "false").lower() == "true"
        self.model_name = os.getenv(
            "ML_MODEL_NAME", "protectai/deberta-v3-base-prompt-injection-v2"
        )
        self.pipe = None
        self.loaded = False

    def load(self):
        if not self.enabled:
            return
        try:
            from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
            tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
            self.pipe = pipeline(
                "text-classification",
                model=model,
                tokenizer=tokenizer,
                truncation=True,
                max_length=512,
            )
            self.loaded = True
            print(f"[ShieldLLM] Stage 2 ML classifier loaded: {self.model_name}")
        except Exception as exc:
            print(f"[ShieldLLM] Stage 2 ML classifier unavailable ({exc}). Falling back to Stage 1.")
            self.loaded = False

    def predict(self, text: str) -> Dict:
        if not self.loaded or not self.pipe:
            return {"used": False, "is_injection": False, "score": 0.0, "label": "DISABLED"}
        result = self.pipe(text)[0]
        label = str(result["label"]).upper()
        score = float(result["score"])
        is_injection = label == "INJECTION"
        return {
            "used": True,
            "is_injection": is_injection,
            "score": round(score if is_injection else 0.0, 4),
            "label": label,
        }
