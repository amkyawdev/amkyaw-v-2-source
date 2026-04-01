"""
Amkyaw-V-1 (Sailor2) - Burmese Chat Interface
Optimized for Burmese language output
"""

import gradio as gr
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

MODEL_NAME = "amkyawdev/amkyaw-v-1"

# Enhanced system prompt for Burmese
SYSTEM_PROMPT = """မင်းက မြန်မာ AI ဖြစ်တယ်။ မြန်မာလိုပဲ ပြန်ဖြေရမယ်။
မြန်မာစာ သုံးပါ။ အင်္ဂလိပ်စာ မသုံးပနားမော်ပါ။
မြန်မာဘာသာစကားနဲ့ ပါးပါးရှိကောင်းစွာ ပြန်ဖြေပါ။
စာသားများသည် ပိုပြီးတည်ငြိမ်ပါ။ ထပ်တလဲလဲ မလုပ်ပနားမော်ပါ။"""

print("Loading model...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME, 
    torch_dtype=torch.bfloat16, 
    device_map="auto"
)

if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

print("Model loaded!")

def chat_fn(message, history):
    # Extract text from message
    user_input = message["text"] if isinstance(message, dict) else message
    
    if not user_input:
        return "မေးခွန်းရေးပါ။"
    
    # Build conversation with system prompt
    messages = f"### Instruction:\n{SYSTEM_PROMPT}\n\n"
    
    # Add conversation history
    for user_msg, bot_msg in history:
        messages += f"### User:\n{user_msg}\n\n### Response:\n{bot_msg}\n\n"
    
    # Current message
    messages += f"### User:\n{user_input}\n\n### Response:\n"
    
    try:
        inputs = tokenizer(messages, return_tensors="pt", truncation=True, max_length=512)
        
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=200,  # More tokens for better responses
                temperature=0.5,     # Lower temperature for more focused output
                top_p=0.85,
                top_k=50,           # Add top_k for better quality
                do_sample=True,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=tokenizer.eos_token_id,
                repetition_penalty=1.15,  # Slightly higher to prevent repeats
                no_repeat_ngram_size=4     # Prevent 4-gram repeats
            )
        
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract only the response part
        if "### Response:" in response:
            parts = response.split("### Response:")
            response = parts[-1].strip()
        
        # Remove any trailing user messages
        if "### User:" in response:
            response = response.split("### User:")[0].strip()
        
        # Clean up
        response = response.strip()
        
        if not response:
            return "မဖြေတတ်ပါသည်။"
        
        return response
        
    except Exception as e:
        return f"Error: {str(e)}"


demo = gr.ChatInterface(
    fn=chat_fn,
    title="🇲🇲 Amkyaw-V-1 မြန်မာချက်",
    description="မြန်မာလို ပြာနိုင်ပါဝါ",
    examples=[
        ["မင်္ဂလာပါ"],
        ["နာမည်ဘယ်လဲ"],
        ["ရန်ကုန်မြို့သည် ဘယ်မှာလဲ"],
        ["မြန်မာစာ သင်ယူနည်း"],
    ]
)

demo.launch()
