---
library_name: transformers
tags:
- burmese
- llm
- sailor2
- qwen2
- text-generation
- nlp
license: apache-2.0
---

# 🇲🇲 Amkyaw-V-1 (Sailor2)

Burmese Language Model based on Sailor2 (Qwen2-1B)

## Model Details

| Property | Value |
|----------|-------|
| Base Model | Sailor2-1B (Qwen2) |
| Model Type | Causal Language Model |
| Parameters | ~1B |
| Hidden Size | 896 |
| Layers | 48 |
| Attention Heads | 14 |
| Language | Burmese (Myanmar), English + 14 SEA languages |
| License | Apache 2.0 |

## Supported Languages

Burmese, English, Chinese, Cebuano, Ilocano, Indonesian, Javanese, Khmer, Lao, Malay, Sundanese, Tagalog, Thai, Vietnamese

## Quick Start

```python
from transformers import pipeline

# Load model
generator = pipeline("text-generation", model="amkyawdev/amkyaw-v-1")

# Generate text
result = generator("မင်္ဂလာပါ", max_new_tokens=50)
print(result[0]["generated_text"])
```

## Generation Parameters (Recommended)

| Parameter | Recommended |
|-----------|-------------|
| Temperature | 0.7 - 0.9 |
| Top P | 0.85 - 0.95 |
| Max New Tokens | 50 - 200 |

## Using AutoModel

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("amkyawdev/amkyaw-v-1")
model = AutoModelForCausalLM.from_pretrained("amkyawdev/amkyaw-v-1")

inputs = tokenizer("မင်္ဂလာပါ", return_tensors="pt")
outputs = model.generate(**inputs, max_new_tokens=50)
print(tokenizer.decode(outputs[0]))
```

## License

Apache 2.0 - See LICENSE file for details

## Acknowledgments

Based on [Sailor2](https://huggingface.co/sail/Sailor2-1B) by Sea AI Lab
