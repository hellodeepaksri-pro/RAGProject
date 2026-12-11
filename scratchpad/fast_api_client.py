from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx

def printResponse(command:str, response:httpx.Response):
    print("Command is: "+command+"\n")
    print("Status code is: "+str(response.status_code)+":\n")
    print("JSON Response is\n"+str(response.json())+":\n")

Base_URL = "http://127.0.0.1:8000/"

def main():

    client = httpx.Client(base_url=Base_URL,timeout=5)
    try:
        #List All Answers
        responce = client.get("/answers")
        printResponse("List All Answers",responce)

        #List only specific Answer
        responce = client.get("/answers/2")
        printResponse("List specific Answer",responce)

        #Try a non existent Id
        responce = client.get("/answers/999")
        printResponse("List specific non existent Id",responce)

        # 4. Create a valid new answer (POST /answers -> 201)
        new_answer = {
        "question": "What does ASGI stand for?",
        "text": "Asynchronous Server Gateway Interface.",
        "cost_usd": 0.00019,
        "latency_s": 0.62,
        "retries": 2,
        }
        responce = client.post("/answers", json=new_answer)
        printResponse("4. Create Valid Answer", responce)
        
    finally:
        client.close()

if __name__== "__main__":
    try:
        main()
    except httpx.ConnectError:
        print(
        f"Could not connect to {Base_URL}. Make sure Uvicorn is running:\n"
        "  uvicorn fast_api:app --reload"
    )