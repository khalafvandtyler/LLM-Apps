# Sentiment Classifier with LoRA (Low-Rank Adaptation)

A small supervised fine-tuning project that teaches Qwen 2.5 1.5B Instruct to classify text as `positive`, `negative`, or `neutral` using LoRA (Low-Rank Adaptation).

## Files

- `data/train.jsonl`: training examples
- `data/test.jsonl`: held-out examples for evaluation
- `train.py`: applies LoRA and fine-tunes Qwen
- `predict.py`: loads the base model plus the saved LoRA adapter and predicts sentiment

## 1. Create an environment

Python 3.10 or 3.11 is recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\\Scripts\\activate    # Windows PowerShell
pip install -r requirements.txt
```

## 2. Train

```bash
python3 train.py
```

Optional settings:

```bash
python3 train.py --epochs 4 --output_dir outputs/my-sentiment-adapter
```

The default base model is `Qwen/Qwen2.5-1.5B-Instruct`. The first run downloads the model from Hugging Face.

A CUDA GPU is strongly recommended. The script uses ordinary LoRA (not 4-bit QLoRA). On CPU, training a 1.5B model will be very slow and may require substantial RAM.

## 3. Predict

```bash
python3 predict.py
```

Or provide one text:

```bash
python3 predict.py --text "The delivery was quick and the product is excellent."
```

If you trained to a different output directory, pass it with `--adapter`.

## 4. Dataset format

Each JSONL line contains a three-message conversation: system instruction, user text, and assistant label. Keep the held-out `test.jsonl` examples out of training.

The included dataset is a starter dataset for learning, not a production-quality sentiment benchmark. Add diverse, correctly labeled examples and evaluate on a larger independent dataset before drawing conclusions.

## 5. Important notes

- LoRA trains a small set of adapter weights while keeping the base model weights frozen.
- The training script uses the Qwen chat template.
- This example trains on the full formatted conversation, including the prompt. For more advanced training, mask prompt tokens so loss is calculated only on the assistant response.
- The model's generated label is not a calibrated confidence score.
- Sentiment can be ambiguous or mixed. The three-label setup forces one label, so define a consistent labeling policy for your own data.
