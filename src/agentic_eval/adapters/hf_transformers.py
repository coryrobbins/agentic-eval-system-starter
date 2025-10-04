
class HFAdapter:
    def __init__(self, model_name: str | None = None):
        self.model_name = model_name or "sshleifer/tiny-gpt2"
        from transformers import AutoTokenizer, AutoModelForCausalLM
        import torch
        self.torch=torch
        self.tok=AutoTokenizer.from_pretrained(self.model_name)
        self.model=AutoModelForCausalLM.from_pretrained(self.model_name)
    def generate(self, sample, decode, noise, seed: int):
        torch=self.torch; g=torch.Generator().manual_seed(seed)
        inputs=self.tok(sample["prompt"], return_tensors="pt")
        kwargs={"do_sample":True,"temperature":float(decode.get("temperature",0.7)),
                "top_p":float(decode.get("top_p",0.9)),"max_new_tokens":int(decode.get("max_new_tokens",64))}
        if int(decode.get("top_k",0))>0: kwargs["top_k"]=int(decode["top_k"])
        import time; start=time.time()
        out=self.model.generate(**inputs, **kwargs, pad_token_id=self.tok.eos_token_id, generator=g)
        ms=(time.time()-start)*1000.0
        text=self.tok.decode(out[0], skip_special_tokens=True)
        return {"text":text,"tokens":len(text.split()),"latency_ms":ms}
