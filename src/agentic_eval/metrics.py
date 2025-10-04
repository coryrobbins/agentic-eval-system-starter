
def distinct_n(text: str, n: int = 2) -> float:
    toks=text.split()
    if len(toks)<n: return 0.0
    ngrams={tuple(toks[i:i+n]) for i in range(len(toks)-n+1)}
    return len(ngrams)/max(1,(len(toks)-n+1))
def repetition_rate(text: str) -> float:
    toks=text.split()
    if len(toks)<2: return 0.0
    return sum(1 for i in range(1,len(toks)) if toks[i]==toks[i-1])/len(toks)
def quality_proxy(sample, output) -> float:
    text=output.get("text",""); task=sample.get("task","generic")
    if task=="qa": return 1.0/(1.0+len(text.split())/20.0)
    if task=="summarize": return min(1.0, distinct_n(text,2)*1.5)
    if task=="creative": return min(1.0, distinct_n(text,1))
    return 0.5
def compute_metrics(sample, output):
    text=output.get("text","")
    return {
        "quality": quality_proxy(sample, output),
        "distinct2": distinct_n(text,2),
        "repetition": repetition_rate(text),
        "latency_ms": float(output.get("latency_ms",0.0)),
        "tokens": float(output.get("tokens",0.0)),
    }
