import os, sys, time, sqlite3, statistics, datetime, re
from pathlib import Path
import numpy as np

sys.path.insert(0, "")  # the repo root, one level above src/

try:
    from src.hello_llm import ask, call, MODEL
except ModuleNotFoundError as e:
    if e.name not in ("src", "src.hello_llm"):  # a missing package (dotenv, openai): show its real error
        raise
    raise RuntimeError(
        f"src/hello_llm.py not found in {Path('..').resolve()}: check your repo structure "
        "and finish Lab Step 2, or set RUN_CAPSTONE = False"
    ) from e

USING = "your src/hello_llm.py"

print("OpenAI key :", "set ✓" if os.environ.get("OPENAI_API_KEY") else "MISSING ✗")
print("Model      :", MODEL)
print("Using      :", USING)

#- **Cost / query:** the mean cost of one answer, from token usage × price.
#- **Latency p50 / p95:** the median wall-clock time of one answer, and the time 95% of answers beat.

PRICE_IN, PRICE_OUT = 0.15, 0.60    # USD per 1M tokens for gpt-4o-mini: the list price when written; check the OpenAI pricing page
QUESTIONS = ["What is RAG in one sentence?", "Why might an LLM hallucinate?", "What does an API key protect?",
             "Name one risk of putting company documents into a chatbot.", "What is a system prompt?"]

rows = []
for q in QUESTIONS:
    t0 = time.perf_counter()
    r = call(q)
    seconds = time.perf_counter() - t0
    cost = r.usage.prompt_tokens * PRICE_IN / 1_000_000 + r.usage.completion_tokens * PRICE_OUT / 1_000_000
    rows.append({"question": q, "seconds": seconds, "cost": cost})
    print(f"{seconds:5.2f} s   ${cost:.6f}   {r.usage.prompt_tokens:>3} in / {r.usage.completion_tokens:>3} out   {q}")

cost_per_query = statistics.mean(x["cost"] for x in rows)
latency = sorted(x["seconds"] for x in rows)
p50, p95 = float(np.percentile(latency, 50)), float(np.percentile(latency, 95))
print(f"\nCost / query      : ${cost_per_query:.6f}  (mean of {len(rows)} calls)")
print(f"Latency p50 / p95 : {p50:.2f}s / {p95:.2f}s")


## §2 · When NOT to use AI, side by side  *(slides 38–39)*
#**1 · Look up an order status → a database.** A three-row table, created in memory (nothing is written to disk):
#(the model's line is model-dependent): the database says `shipped`, exactly, in a fraction of a millisecond and for nothing. 
# The model has never seen your orders. A good answer says it can't know; a bad one invents a status. Either way it is slower, costs money, and can't be right except by luck.


db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (order_id TEXT PRIMARY KEY, status TEXT)")
db.executemany("INSERT INTO orders VALUES (?, ?)", [("A-1041", "delivered"), ("A-1042", "shipped"), ("A-1043", "cancelled")])

t0 = time.perf_counter()
status = db.execute("SELECT status FROM orders WHERE order_id = ?", ("A-1042",)).fetchone()[0]
db_ms = (time.perf_counter() - t0) * 1000
print(f"database : {status}   ({db_ms:.2f} ms, $0)")

t0 = time.perf_counter()
answer = ask("What is the status of order A-1042?")
print(f"model    : {answer}   ({time.perf_counter() - t0:.2f} s)")

#Compute a tax bill → a calculator.** 18.5% on the income above 250,000, plus a 4% cess on that tax:
#**What you should see:** the Python line is exact:
#python : 189,430.69
#model  : 186,000.
#The model's output is model-dependent. Compare it digit by digit: an answer that is close but wrong is the dangerous kind, because it looks right. 
# Run it again and it may change. A regulated number needs the same answer every time, so it goes to code.

income, threshold, rate, cess = 1_234_567, 250_000, 0.185, 0.04
tax = (income - threshold) * rate * (1 + cess)
print(f"python : {tax:,.2f}")
print("model  :", ask(f"An income of {income:,} is taxed at {rate:.1%} on the amount above {threshold:,}, "
                      f"plus a {cess:.0%} cess on that tax. What is the total tax? Reply with the number only."))