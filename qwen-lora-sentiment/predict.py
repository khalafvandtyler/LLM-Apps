import argparse
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

BASE_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
SYSTEM_PROMPT = (
    "You are a sentiment classification assistant. Classify the sentiment "
    "of the supplied text as exactly one of: positive, negative, neutral. "
    "Return only the label, with no explanation."
)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--adapter", default="outputs/qwen-sentiment-lora")
    parser.add_argument("--model", default=BASE_MODEL)
    parser.add_argument("--text", default=None)
    args = parser.parse_args()

    tokenizer = AutoTokenizer.from_pretrained(args.adapter, trust_remote_code=True)
    dtype = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else (
        torch.float16 if torch.cuda.is_available() else torch.float32
    )
    base = AutoModelForCausalLM.from_pretrained(
        args.model,
        torch_dtype=dtype,
        device_map="auto" if torch.cuda.is_available() else None,
        trust_remote_code=True,
    )
    model = PeftModel.from_pretrained(base, args.adapter)
    model.eval()

    def classify(text):
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ]
        prompt = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = tokenizer(prompt, return_tensors="pt")
        if torch.cuda.is_available():
            inputs = {k: v.to(model.device) for k, v in inputs.items()}
        with torch.no_grad():
            output = model.generate(
                **inputs,
                max_new_tokens=8,
                do_sample=False,
                pad_token_id=tokenizer.eos_token_id,
            )
        new_tokens = output[0][inputs["input_ids"].shape[1]:]
        return tokenizer.decode(new_tokens, skip_special_tokens=True).strip()

    if args.text:
        print(classify(args.text))
    else:
        print("Sentiment classifier ready. Type 'quit' to exit.")
        while True:
            text = input("\nText> ").strip()
            if text.lower() in {"quit", "exit"}:
                break
            if text:
                print("Sentiment:", classify(text))

if __name__ == "__main__":
    main()
