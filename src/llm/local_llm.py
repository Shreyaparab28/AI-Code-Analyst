# src/llm/local_llm.py
import os
from typing import List, Dict

from transformers import AutoModelForCausalLM, AutoTokenizer, TextStreamer, pipeline
import torch

_MODEL = None
_TOKENIZER = None
_PIPE = None

def _load():
    global _MODEL, _TOKENIZER, _PIPE
    if _PIPE is not None:
        return

    model_id = os.getenv("LOCAL_LLM_ID", "Qwen/Qwen2.5-1.5B-Instruct")
    device = 0 if torch.cuda.is_available() else -1
    torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32

    _TOKENIZER = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    _MODEL = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=torch_dtype,
        device_map="auto" if device == 0 else None,
        trust_remote_code=True,
    )
    _PIPE = pipeline(
        "text-generation",
        model=_MODEL,
        tokenizer=_TOKENIZER,
        device=device,
    )

def chat(messages: List[Dict[str, str]], max_new_tokens: int | None = None) -> str:
    """
    Minimal chat-style wrapper. Messages = [{"role": "system|user|assistant", "content": "..."}]
    Returns assistant string.
    """
    _load()
    sys = ""
    conv = []
    for m in messages:
        role = m.get("role", "user")
        content = m.get("content", "")
        if role == "system":
            sys += content + "\n"
        else:
            conv.append(f"{role.upper()}: {content}")
    prompt = (sys + "\n" if sys else "") + "\n".join(conv) + "\nASSISTANT:"

    max_new = max_new_tokens or int(os.getenv("LLM_MAX_NEW_TOKENS", "400"))

    out = _PIPE(
        prompt,
        max_new_tokens=max_new,
        do_sample=True,
        temperature=0.3,
        top_p=0.9,
        repetition_penalty=1.05,
        eos_token_id=_TOKENIZER.eos_token_id,
    )[0]["generated_text"]

    # Return only assistant tail
    tail = out.split("ASSISTANT:", 1)[-1]
    return tail.strip()
