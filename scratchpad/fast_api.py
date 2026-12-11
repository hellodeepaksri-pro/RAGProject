from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx

app=FastAPI(title="Deepak S first FastAPI app")

class AnswerIn(BaseModel):
    question: str
    text: str
    cost_usd: float
    latency_s: float
    retries: int = 0

class AnswerOut(AnswerIn):
    id: int

#My temporary data store. This can be stored in DB as well
answers_store = [

    AnswerOut(
        id=1,
        question="What is the capital of France?",
        text="The capital of France is Paris.",
        cost_usd=0.000120,
        latency_s=0.45,
        retries=0,
    ),
    AnswerOut(
        id=2,
        question="How does exponential backoff work?",
        text="It increases the wait time exponentially between failed retry attempts.",
        cost_usd=0.000280,
        latency_s=1.15,
        retries=2,
    )
]

# @app.get("/answers", response_model=list[AnswerOut]) is a Python decorator
# that tells FastAPI to run the function directly below it whenever an HTTP GET request
# hits /answers, and to format and validate the returned data as a JSON list of AnswerOut objects.

@app.get("/answers",response_model=list[AnswerOut])
def return_all_items():
    return answers_store

# To return specific ID
@app.get("/answers/{input_id}", response_model=AnswerOut)
def return_specific_item(input_id: int):
    for item in answers_store:
        if item.id == input_id:
            return item
    raise HTTPException(status_code=404, detail="Answer not found")

# To create a new item
# The double asterisk (**) in **payload.model_dump() is Python's dictionary unpacking operator
# it takes all key-value pairs inside the dictionary and passes them as 
# individual keyword arguments (key=value) to AnswerOut(...).

# Single * unpacks an ordered collection (like a list or tuple) 
# into positional arguments (a, b, c), ex asyncio.gather()
# whereas double ** unpacks a dictionary into named keyword arguments (key1=val1, key2=val2).

@app.post("/answers", response_model=AnswerOut, status_code=201)
def create_answer(payload : AnswerIn):
    newId = len(answers_store) +1
    record = AnswerOut(id=newId, **payload.model_dump())
    answers_store.append(record)
    return record

