class VertexAdapter:
    def generate(self, sample, decode, noise, seed:int):
        text=f"[vertex] {sample.get('prompt','')}"
        return {"text":text,"tokens":len(text.split()),"latency_ms":1.0}
