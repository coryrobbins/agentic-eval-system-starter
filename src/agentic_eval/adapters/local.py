
import random
class LocalAdapter:
    def generate(self, sample, decode, noise, seed: int):
        rnd=random.Random(seed + hash(sample['id'])%10_000 + noise.get('batch_size',1))
        temp=decode.get("temperature",0.7); top_p=decode.get("top_p",0.9); top_k=decode.get("top_k",50)
        penalty=decode.get("repetition_penalty",1.0)
        style=["concise","robust","detailed","pragmatic","elegant"][int((temp*3+top_p*2+(0 if top_k==0 else 0.5)))%5]
        text=f"[{style}] {sample['prompt']} :: temp={temp:.2f}, p={top_p:.2f}, k={top_k}, rp={penalty:.2f}"
        bs=noise.get('batch_size',1); latency_ms=max(10.0,120.0/bs + rnd.uniform(-5,5))
        tokens=max(10, int(12 + (top_p*10) - (penalty-1.0)*5 + rnd.randint(-3,3)))
        return {"text":text,"tokens":tokens,"latency_ms":latency_ms}
