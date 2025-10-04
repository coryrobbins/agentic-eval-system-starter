
from .adapters.local import LocalAdapter
from .adapters.openai_adapter import OpenAIAdapter
from .adapters.hf_transformers import HFAdapter
from .adapters.bedrock_adapter import BedrockAdapter
from .adapters.vertex_adapter import VertexAdapter
from .settings import Settings
def get_adapter(settings: Settings):
    p=settings.provider.lower()
    if p=="local": return LocalAdapter()
    if p=="openai": return OpenAIAdapter(model=settings.openai_model, api_key=settings.openai_api_key)
    if p=="hf": return HFAdapter(model_name=settings.hf_model)
    if p=="bedrock": return BedrockAdapter()
    if p=="vertex": return VertexAdapter()
    raise ValueError(f"Unknown provider: {settings.provider}")
