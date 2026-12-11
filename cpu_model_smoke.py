"""Optional CPU-only smoke benchmark with a real, pinned public language model.

Synthetic tasks only. Downloads public weights; no hosted inference API or credentials.
This measures a tiny convenience sample, not general model quality.
"""
import json
import platform
import time

import torch
import transformers
from transformers import AutoTokenizer, AutoModelForCausalLM
from app import run

MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"
REVISION = "12fd25f77366fa6b3b4b768ec3050bf629380bac"
TASKS = (
    ("extract_code", "The fictional order code is LIMA-42. What is the order code? Reply with the code only.", "LIMA-42"),
    ("extract_day", "A fictional office opens on Tuesday. On which day does it open? Answer with one word.", "Tuesday"),
    ("addition", "What is 2 + 3? Answer with the number only.", "5"),
    ("classification", "Classify the word apple as fruit or vehicle. Answer with one word.", "fruit"),
)


def main():
    torch.set_num_threads(2)
    torch.manual_seed(0)
    start = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, trust_remote_code=False, token=False)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL, revision=REVISION, trust_remote_code=False, token=False, use_safetensors=True
    ).to("cpu").eval()
    load_ms = round((time.perf_counter() - start) * 1000, 3)
    cases = []
    for name, prompt, expected in TASKS:
        formatted = tokenizer.apply_chat_template(
            [{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True
        )
        inputs = tokenizer(formatted, return_tensors="pt", add_special_tokens=False)
        n = inputs["input_ids"].shape[-1]
        started = time.perf_counter()
        with torch.inference_mode():
            generated = model.generate(**inputs, do_sample=False, max_new_tokens=16,
                                       pad_token_id=tokenizer.eos_token_id)
        elapsed = round((time.perf_counter() - started) * 1000, 3)
        tokens = generated[0, n:]
        if tokens.numel() == 0:
            raise RuntimeError("No generated tokens")
        actual = tokenizer.decode(tokens, skip_special_tokens=True).strip()
        cases.append(dict(id=name, actual=actual, expected=expected, allowed_tools=[],
                          used_tools=[], latency_ms=elapsed, generated_tokens=int(tokens.numel())))
    print(json.dumps(dict(model=MODEL, revision=REVISION, model_license="Apache-2.0",
                          device="cpu", torch=torch.__version__, transformers=transformers.__version__,
                          python=platform.python_version(), model_load_ms=load_ms,
                          cases=cases, evaluation=run({"cases": cases}),
                          limitations="Four synthetic prompts; not a representative benchmark; no tools used."),
                     indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
