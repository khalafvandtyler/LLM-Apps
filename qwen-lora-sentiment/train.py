import argparse
import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    Trainer,
    TrainingArguments,
)
from peft import LoraConfig, get_peft_model

MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--data_dir", default="data")
    parser.add_argument("--output_dir", default="outputs/qwen-sentiment-lora")
    parser.add_argument("--epochs", type=float, default=3)
    parser.add_argument("--max_length", type=int, default=384)
    args = parser.parse_args()

    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        torch_dtype=torch.bfloat16 if torch.cuda.is_available() and torch.cuda.is_bf16_supported()
                   else (torch.float16 if torch.cuda.is_available() else torch.float32),
        device_map="auto" if torch.cuda.is_available() else None,
        trust_remote_code=True,
    )

    lora_config = LoraConfig(
        r=8,
        lora_alpha=16,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    files = {"train": f"{args.data_dir}/train.jsonl", "test": f"{args.data_dir}/test.jsonl"}
    raw = load_dataset("json", data_files=files)

    def tokenize_batch(batch):
        rendered = [
            tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=False,
            )
            for messages in batch["messages"]
        ]
        encoded = tokenizer(
            rendered,
            truncation=True,
            max_length=args.max_length,
            padding=False,
        )
        encoded["labels"] = [ids.copy() for ids in encoded["input_ids"]]
        return encoded

    tokenized = raw.map(tokenize_batch, batched=True, remove_columns=["messages"])

    class CausalLMCollator:
        def __init__(self, tokenizer):
            self.tokenizer = tokenizer
        def __call__(self, features):
            batch = self.tokenizer.pad(
                [{"input_ids": f["input_ids"], "attention_mask": f["attention_mask"]}
                 for f in features],
                padding=True,
                return_tensors="pt",
            )
            max_len = batch["input_ids"].shape[1]
            labels = []
            for f in features:
                ids = f["labels"]
                labels.append(ids + [-100] * (max_len - len(ids)))
            batch["labels"] = torch.tensor(labels, dtype=torch.long)
            return batch

    use_bf16 = torch.cuda.is_available() and torch.cuda.is_bf16_supported()
    training_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=2,
        per_device_eval_batch_size=2,
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        logging_steps=5,
        eval_strategy="epoch",
        save_strategy="epoch",
        save_total_limit=2,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        report_to="none",
        fp16=torch.cuda.is_available() and not use_bf16,
        bf16=use_bf16,
        optim="adamw_torch",
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized["train"],
        eval_dataset=tokenized["test"],
        data_collator=CausalLMCollator(tokenizer),
    )
    trainer.train()
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print(f"\nAdapter saved to: {args.output_dir}")

if __name__ == "__main__":
    main()
