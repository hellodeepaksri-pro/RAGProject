import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

class QuestionIn(BaseModel):
    Question:str


def dummyModel():
    return "RAG stands for Retrieval-Augmented Generation, combining search with combining search with an LLM."

#In this program asyncio.sleep() is the only thing creating the visible typing delay(simulating streaming),
# Python yields all 15 words in a few microseconds, which looks instantaneous to human eyes.

async def getResponseInStream():
    response = dummyModel()

    #The delivery pipeline: yield hands each word out one by one instead of waiting for a full list, 
    for i, word in enumerate(response.split(" ")):
        if i==0:
            yield word
        else:
            yield word + " "
        await asyncio.sleep(1)

async def main():
    streamingResponse =  getResponseInStream()
    print("Streaming Resonse is:\n")

    # flush=True forces the terminal to display each word immediately
    async for chunk in streamingResponse:
        print(chunk, end="", flush=True)

if __name__=="__main__":
    asyncio.run(main())
