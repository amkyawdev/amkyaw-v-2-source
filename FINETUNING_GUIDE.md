# 🔧 Amkyaw-V-1 Fine-tuning Complete Guide

---

## 📋 Inference Configuration

```python
generation_config = {
    "max_new_tokens": 300,    # စာကြောင်းရှည်ရှည်နှင့် ပြည့်ပြည့်စုံစုံ ထွက်လာစေရန်
    "temperature": 0.7,       # တိကျမှုနှင့် တီထွင်နိုင်စွမ်းကို မျှတစေရန်
    "top_p": 0.9,
    "do_sample": True,
    "repetition_penalty": 1.1 # စာသားများ ထပ်ခါတလဲလဲ ဖြစ်ခြင်းကို ကာကွယ်ရန်
}

outputs = model.generate(**inputs, **generation_config)
```

---

## 📋 Training Arguments

```python
from transformers import TrainingArguments

training_args = TrainingArguments(
    output_dir="./amkyaw-v-2-output",
    per_device_train_batch_size=4,
    gradient_accumulation_steps=4,
    learning_rate=5e-5,        # ဖြည်းဖြည်းချင်း အသေးစိတ် သင်ယူနိုင်ရန်
    lr_scheduler_type="cosine", # အစတွင် ဖြည်းဖြည်းသင်ပြီး အဆုံးတွင် တည်ငြိမ်သွားစေရန်
    bf16=True,                 # FP16 အစား BF16 ကိုသာ သုံးပါ
    fp16=False,
    optim="paged_adamw_32bit", # GPU Memory ချွေတာရန် အကောင်းဆုံး Optimizer
    logging_steps=10,
    save_steps=100,
    warmup_ratio=0.1
)
```

---

## 📋 LoRA Configuration

```python
from peft import LoraConfig

lora_config = LoraConfig(
    r=32,               # Model ၏ သင်ယူနိုင်စွမ်း Capacity အတွက် r=32 သို့မဟုတ် 64 ထားပါ
    lora_alpha=64,      # များသောအားဖြင့် r ၏ ၂ ဆ ထားရှိပါသည်
    target_modules=[
        "q_proj", "k_proj", "v_proj", "o_proj", 
        "gate_proj", "up_proj", "down_proj"
    ],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)
```

---

## 📋 Model Loading

```python
import torch
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    "amkyawdev/amkyaw-v-1",
    torch_dtype=torch.bfloat16, # GPU Support ပေးလျှင် BF16 သည် အမြန်ဆုံးနှင့် အတိကျဆုံးဖြစ်သည်
    device_map="auto",         # GPU Memory ပေါ်မူတည်၍ အလိုအလျောက် ခွဲဝေရန်
    trust_remote_code=True
)
```

---

## 📋 Tokenizer Setup & ChatML Format

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("amkyawdev/amkyaw-v-1")

# Padding Token မရှိပါက EOS Token ကို အသုံးပြုရန်
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

# ChatML Format (User နှင့် AI အပြန်အလှန် စကားပြောရန် အကောင်းဆုံး Format)
def format_chatml(example):
    system_prompt = "မင်းက amkyawdev ဖန်တီးထားတဲ့ အသိဉာဏ်မြင့် မြန်မာ AI အဖော်မွန် ဖြစ်တယ်။"
    text = f"<|im_start|>system
{system_prompt}<|im_end|>\n"
    text += f"<|im_start|>user
{example['instruction']}<|im_end|>\n"
    text += f"<|im_start|>assistant
{example['output']}<|im_end|>"
    return {"text": text}

dataset = dataset.map(format_chatml)
```

---

## 📋 Complete Fine-tuning Script

```python
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    DataCollatorForLanguageModeling
)
from peft import LoraConfig, get_peft_model, TaskType
from datasets import Dataset

# 1. Tokenizer
tokenizer = AutoTokenizer.from_pretrained("amkyawdev/amkyaw-v-1")
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

# 2. Model
model = AutoModelForCausalLM.from_pretrained(
    "amkyawdev/amkyaw-v-1",
    torch_dtype=torch.bfloat16,
    device_map="auto",
    trust_remote_code=True
)

# 3. LoRA Config
lora_config = LoraConfig(
    r=32,
    lora_alpha=64,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type=TaskType.CAUSAL_LM
)

model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

# 4. Training Arguments
training_args = TrainingArguments(
    output_dir="./amkyaw-v-2-output",
    per_device_train_batch_size=4,
    gradient_accumulation_steps=4,
    learning_rate=5e-5,
    lr_scheduler_type="cosine",
    bf16=True,
    fp16=False,
    optim="paged_adamw_32bit",
    logging_steps=10,
    save_steps=100,
    warmup_ratio=0.1,
    num_train_epochs=3
)

# 5. Data Collator
data_collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)

# 6. Trainer (using native Trainer instead of SFTTrainer)
from transformers import Trainer

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset,
    tokenizer=tokenizer,
    data_collator=data_collator
)

# 7. Train
trainer.train()

# 8. Save
model.save_pretrained("./amkyaw-v-2")
tokenizer.save_pretrained("./amkyaw-v-2")
```

---

## 📋 Inference Example

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("amkyawdev/amkyaw-v-1")
model = AutoModelForCausalLM.from_pretrained("amkyawdev/amkyaw-v-1")

if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

prompt = "မင်္ဂလာပါ"
inputs = tokenizer(prompt, return_tensors="pt")

outputs = model.generate(
    **inputs,
    max_new_tokens=300,
    temperature=0.7,
    top_p=0.9,
    do_sample=True,
    repetition_penalty=1.1
)

print(tokenizer.decode(outputs[0]))
```

---

## 🔗 Links

- Model: https://huggingface.co/amkyawdev/amkyaw-v-1
- Space: https://huggingface.co/spaces/amkyawdev/amkyaw-v-1-api

---

*Document Version: 2.0*
*Last Updated: 2026-04-01*
