
class OpenAIAdapter:
    def __init__(self, model: str, api_key: str | None = None):
        self.model=model; self.api_key=api_key
    def generate(self, sample, decode, noise, seed: int):
        # Replace with real API call.
        text=f"[openai:{self.model}] {sample.get('prompt','')} (temp={decode.get('temperature',0.7)}, p={decode.get('top_p',0.9)})"
        return {"text":text,"tokens":len(text.split()),"latency_ms":1.0}
