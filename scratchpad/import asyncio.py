import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

class QuestionIn(BaseModel):
    Question:str


def dummyModel():
    return "RAG stands for Retrieval-Augmented Generation, combining search with combining search with an LLM."
