from dataclasses import dataclass
import time, sqlite3
from dotenv import load_dotenv


@dataclass
class Answer:
  question: str
  text: str
  cost_usd: float
  latency_s: float
  retries: int


answers = [
    Answer(
        question="What is the capital of France?",
        text="The capital of France is Paris.",
        cost_usd=0.000120,
        latency_s=0.45,
        retries=0,
    ),
    Answer(
        question="Explain SQLite in-memory databases in one sentence.",
        text="An in-memory SQLite database lives entirely in RAM and vanishes when the connection closes.",
        cost_usd=0.000345,
        latency_s=1.82,
        retries=2,
    ),
    Answer(
        question="How does exponential backoff work?",
        text="It increases the wait time exponentially between failed retry attempts.",
        cost_usd=0.000280,
        latency_s=1.15,
        retries=1,
    ),
]

con = sqlite3.connect(":memory:")  # tonight: data/answers.db
con.execute(
    "CREATE TABLE answers (question TEXT, answer TEXT, cost_usd REAL,"
    " latency_s REAL, retries INTEGER)"
)
con.executemany(
    "INSERT INTO answers VALUES (?, ?, ?, ?, ?)",
    [(a.question, a.text, a.cost_usd, a.latency_s, a.retries) for a in answers],
)
con.commit()

n, total, retried = con.execute(
    "SELECT COUNT(*), COALESCE(SUM(cost_usd), 0), COALESCE(SUM(retries > 0), 0)"
    " FROM answers"
).fetchone()
print(
    f"rows: {n} · total cost ${total:.6f} · answers that needed a retry:"
    f" {retried}"
)

for q, r in con.execute(
    "SELECT question, retries FROM answers WHERE retries > 0 ORDER BY retries"
    " DESC"
):
  print(f"  retries={r}  {q[:50]}")

