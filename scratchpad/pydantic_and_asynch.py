# in Python, BaseModel  refers to the core class from the pydantic library (frequently used with FastAPI)
# used for data validation and settings management.
#When you see something  from pydantic import BaseModel, 
# here is what it means when used in a class:

#What BaseModel Does

#When you create a class that inherits from BaseModel—for example, class User(BaseModel):—
# it automatically gives your class superpowers to check and clean incoming data:

#• Type Checking & Validation: If you define age: int and someone passes "not_a_number", Pydantic will immediately raise a clear error instead of letting bad data break your program later.
#• Automatic Type Conversion: If someone passes "25" (as text) for age: int, BaseModel automatically converts it into the integer 25.
#• Easy JSON Conversion: It gives your objects built-in methods like .model_dump() and .model_dump_json() to easily turn Python data into dictionaries or JSON (which is why FastAPI uses it heavily for API requests and responses).


import json, os, sys, time, asyncio
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError
from openai import OpenAI
import helpers as h
from openai import AsyncOpenAI

load_dotenv()    # reads ../.env if there is one; a key already set wins

client = OpenAI()
#import wk02_helpers as h

print("Python     :", sys.version.split()[0], "✓" if sys.version_info >= (3, 10) else "✗ (needs 3.10 or later)")
print("OpenAI key :", "set ✓" if os.environ.get("OPENAI_API_KEY") else "MISSING ✗ (only §3 and §6 need it)")
print("Helper     :", "wk02_helpers ✓")
MODEL = "gpt-4o-mini"
PRICE_IN, PRICE_OUT = 0.15, 0.60                     # USD per 1M tokens: gpt-4o-mini list price when written

# In below code, BaseModel is the parent class from the pydantic library 
# that turns User into a smart data container 
# capable of automatically checking and converting data types.
# By putting (BaseModel) inside class User(BaseModel):, 
# User class inherits built-in rules and tools from Pydantic

class User(BaseModel):
    name: str
    age: int
    email: Optional[str] = None          # optional: defaults to None if you leave it out

u = User(name="Asha", age=29)
print("u              :", u)
print("u.model_dump() :", u.model_dump())

u2 = User(name="Bo", age="30")           # a string that is clearly a number
print("age='30'       :", u2.age, type(u2.age).__name__)

## §2 · When bad data goes in  
#**Goal:** see the error Pydantic raises, and read it in three parts.

try:
    User(name="Asha", age="not a number")
except ValidationError as exception:
    for e in exception.errors():
        print("which field :", e["loc"][0])
        print("which rule  :", e["type"], "-", e["msg"])
        print("what you sent:", repr(e["input"]))

#**Rules : add limits to a type. 

class BatchSettings(BaseModel):
    batch_size: int = Field(default=5, gt=0, le=20)       # greater than 0, at most 20

print("default ok   :", BatchSettings())
try:
    BatchSettings(batch_size=0)
except ValidationError as exception:
    e = exception.errors()[0]
    print("batch_size=0 :", e["type"], "-", e["msg"])

#This code is validating raw JSON strings (like responses from an AI/LLM) against a strict schema
# to catch bad formatting before your program uses the data.
#In Python, for name, raw in replies.items(): loops through a dictionary 
# and unpacks each key-value pair into two separate variables (name and raw) on every step.

# replies.items(): A dictionary method that hands back all entries as pairs of (key, value).
# name, raw: This is called tuple unpacking. 
# Instead of grabbing the pair as one combined chunk, Python splits it immediately:
# name gets the key (e.g., "A well-formed ").
# raw gets the value (e.g., '{"summary": ...}').
# for ... in ... :: Repeats the indented code block below it once for each entry in the dictionary.

class ExpectedAnswer(BaseModel):
    summary: str
    confidence: float
    sources: list[str]

replies = {
    "A well-formed ": '{"summary": "RAG grounds answers in retrieved text.", "confidence": 0.9, "sources": ["doc1"]}',
    "B wrong type  ": '{"summary": "RAG grounds answers in retrieved text.", "confidence": "high", "sources": ["doc1"]}',
    "C missing     ": '{"summary": "RAG grounds answers in retrieved text.", "confidence": 0.9}',
}
for name, raw in replies.items():
    try:
        parsed = ExpectedAnswer.model_validate_json(raw)
        print(f"{name}: ok · confidence={parsed.confidence} · sources={parsed.sources}")
    except ValidationError as exc:
        e = exc.errors()[0]
        print(f"{name}: {e['loc'][0]} · {e['type']} · input={e['input']!r}")

#Now a real reply. `response_format={"type": "json_object"}` asks the model for JSON; 
# the system prompt describes the shape. Whatever comes back goes through the same check:
#**What you should see** (model-dependent): 
# usually a valid `ExpectedAnswer` with a one-sentence summary, 
# a confidence near 0.9 and an empty `sources` list (the model has no documents to cite yet). 
# If the reply ever comes back off-shape, the `rejected:` line names the field. 
# Either way your code never touches a reply it hasn't checked.


resp = client.chat.completions.create(
model=MODEL, temperature=0, response_format={"type": "json_object"},
messages=[{"role": "system", "content": 'Reply in JSON with keys "summary" (string), "confidence" (number 0-1) '
                                            'and "sources" (list of strings, empty if none).'},
              {"role": "user", "content": "What is retrieval-augmented generation?"}])
raw = resp.choices[0].message.content
try:
    print(ExpectedAnswer.model_validate_json(raw))
except ValidationError as exc:
    print("rejected:", [(e["loc"], e["type"]) for e in exc.errors()])

## §4 · Sync vs async, timed  
#**Goal:** measure the difference between waiting for ten calls one after another 
# and waiting for them together.


q=h.DEMO_QUESTIONS[:3]
#print(q)
length=len(q)

t0=time.perf_counter()

#here we are calling the model 3 times(length of list is 3) in sequence. And this should take more time.

for question in q:
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": question}],
        temperature=0
    )
t_postCall=time.perf_counter()

finalSeconds_synch = t_postCall-t0

print(f"time taken in synch call is {finalSeconds_synch:.2f} for {length} calls")

# Now we will fire all the three requests in Asynch fashion so it can run in parallel

client = AsyncOpenAI()

async def callAsynchOpenAI(question:str)->str:
    response=await client.chat.completions.create(model=MODEL,
                                          messages=[{"role":"user","content":question}],
                                          temperature=0)
    return response.choices[0].message.content

# (tasks.append(callAsynchOpenAI(question))): Calls callAsynchOpenAI(question) without await. 
# Because callAsynchOpenAI is an async function, calling it doesn't send the OpenAI request yet
# —it creates a lightweight coroutine object (an unstarted task) and adds it to tasks.
# (return await asyncio.gather(*tasks)):
# *tasks (Argument Unpacking): Unpacks the single list tasks into individual positional arguments.
# asyncio.gather(...): Takes all those unpacked coroutines, 
# schedules them onto the event loop at the same time so they run concurrently, 
# and collects their return values in the exact same order as q.
# await: Pauses getAllAnswers() until every single OpenAI request finishes, 
# then returns the final list of answer strings.

#Deep Dive: Why *tasks is Needed
#asyncio.gather() expects separate arguments, not a single list:
#Signature: asyncio.gather(coro_1, coro_2, coro_3, ...)
#Without * (asyncio.gather(tasks)): You pass 1 argument (a list object), 
# which causes a TypeError because a list itself is not awaitable.
#With * (asyncio.gather(*tasks)): Python unpacks the list so it behaves identically to writing below code:
# asyncio.gather(tasks[0], tasks[1], tasks[2], ...)



async def getAllAnswers():
    tasks =[] # defining list for all questions
    for question in q:
        tasks.append(callAsynchOpenAI(question))
   
    return await asyncio.gather(*tasks)

t0=time.perf_counter()
responses = asyncio.run(getAllAnswers())
t_postCall=time.perf_counter()

finalSeconds_Asynch = t_postCall - t0

print(f"time taken in A- synch call is {finalSeconds_Asynch:.2f} for {length} calls")