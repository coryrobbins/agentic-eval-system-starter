class BedrockAdapter:
    def generate(self, sample, decode, noise, seed:int):
        text=f"[bedrock] {sample.get('prompt','')}"
        return {"text":text,"tokens":len(text.split()),"latency_ms":1.0}
