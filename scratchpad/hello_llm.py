import os, sys, time

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()   # reads .env if there is one;

print("Python     :", sys.version.split()[0], "✓" if sys.version_info >= (3, 10) else "✗ (needs 3.10 or later)")
print("OpenAI key :", "set ✓" if os.environ.get("OPENAI_API_KEY") else "MISSING ✗ (see the lab guide, Troubleshooting)")

client = OpenAI()                               # reads OPENAI_API_KEY from the environment: the key never appears in code
MODEL = "gpt-4o-mini"                           # the programme's default model: fast, cheap, good enough to start
print("Model      :", MODEL)



#**Goal:** send one question to the model and print the answer.

#A call to a chat model is a list of **messages**, each with a **role**:
# - `system`: instructions for how to behave (length, tone, what to refuse). It comes first.
# - `user`: the question.

# `temperature=0` asks for the most likely answer each time; we come back to it in §3.

messages = [
    {"role": "system", "content": "You are concise."},
    {"role": "user", "content": "What is RAG in one sentence?"},
]

t0 = time.perf_counter()
resp = client.chat.completions.create(model=MODEL, messages=messages, temperature=0)
seconds = time.perf_counter() - t0

print(resp.choices[0].message.content)
print(f"\n({seconds:.2f} s)")

# Noting few cost parameters


#- `finish_reason` is `stop` when the model finished on its own. `length` means the answer was cut off: worth checking on every call.
#- **Tokens** are the units the model reads and writes (roughly three-quarters of a word in English). You pay for both directions, and output tokens cost four times as much here.
#- The **cost** line is the formula you'll use all programme: tokens in × input price + tokens out × output price. One call costs a fraction of a cent; a thousand calls cost cents. The price is written into the cell, so if it changes, change it in one place.

print("model         :", resp.model)
print("finish_reason :", resp.choices[0].finish_reason)     # "stop" = the model finished; "length" = it hit a token limit
print("tokens in     :", resp.usage.prompt_tokens)          # your messages, as the model counts them
print("tokens out    :", resp.usage.completion_tokens)      # the answer

PRICE_IN, PRICE_OUT = 0.15, 0.60    # USD per 1M tokens for gpt-4o-mini: the list price when written; check the OpenAI pricing page
cost = resp.usage.prompt_tokens * PRICE_IN / 1_000_000 + resp.usage.completion_tokens * PRICE_OUT / 1_000_000
print(f"cost          : ${cost:.6f}")
print(f"×1,000 calls  : ${cost * 1000:.4f}")

#Changing the context but asking same question 
# (model-dependent): two correct answers that read very differently: 
# the first short and technical, 
# the second longer, with an analogy (a waiter taking orders to a kitchen is a common one). 
# The facts don't change; the voice, length and vocabulary do. 
# One sentence of instruction moved all of that, with no change to the model or the question.

question = "Explain what an API is."
for system in ["You are concise.", "You are a patient teacher. Use one everyday analogy and no jargon."]:
    r = client.chat.completions.create(model=MODEL, temperature=0, messages=[
        {"role": "system", "content": system},
        {"role": "user", "content": question}])
    print(f"--- system: {system}\n{r.choices[0].message.content}\n")


#Temperature.** It controls how much the model varies its wording. Two runs at each setting:

#What you should see** (model-dependent): at temperature 0 the two runs usually match; at 1.0 they usually differ. "Usually" is honest: 
# even at 0 the API doesn't promise identical answers.

#**Which to use:** temperature 0 for anything you'll test or measure (your capstone uses 0 from today); 
# higher when you want variety (names, drafts, brainstorming). The practice assignment (§5) explores both settings on your own questions.

naming = [{"role": "system", "content": "You are concise."},
          {"role": "user", "content": "Suggest one name for an assistant that answers questions about company documents. Reply with the name only."}]
for t in (0, 1.0):
    for run in (1, 2):
        r = client.chat.completions.create(model=MODEL, temperature=t, messages=naming)
        print(f"temperature {t:<3} · run {run}: {r.choices[0].message.content}")

MODEL, SYSTEM_PROMPT = "gpt-4o-mini", "You are concise."

def call(question, system=SYSTEM_PROMPT, temperature=0.0):   # the same call as Day 1 and Lab Step 2
        return client.chat.completions.create(model=MODEL, temperature=temperature, messages=[
            {"role": "system", "content": system}, {"role": "user", "content": question}])

def ask(question, system=SYSTEM_PROMPT, temperature=0.0):
        return call(question, system, temperature).choices[0].message.content