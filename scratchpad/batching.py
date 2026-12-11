import time, asyncio
import helpers as h
from openai import AsyncOpenAI
from dotenv import load_dotenv
#  batching: don't fire 1,000 at once  

#Goal:** cap how many calls are in flight. 
# A real API limits requests per minute; a thousand at once earns errors, not speed.

load_dotenv()    # reads ../.env if there is one; a key already set wins
MODEL = "gpt-4o-mini"
#client = AsyncOpenAI()

async def call_LLM(question):
    client = AsyncOpenAI()
    try:
        response = await client.chat.completions.create(model=MODEL,
                                   messages=[{"role":"user","content":question}],
                                   temperature=0)
        return response.choices[0].message.content
    finally:
        await client.close()
    
async def batchCall(Questions, size, fn):
    output = []
    for i in range(0, len(Questions), size):
        chunk = Questions[i:i + size]
        
        tasks = []
        for x in chunk:
            tasks.append(fn(x))
            
        output += await asyncio.gather(*tasks)
        await asyncio.sleep(0.1)

    return output

for size in (10,5,1):
    t0 = time.perf_counter()
    #/Call batch
    responses = asyncio.run(batchCall(h.DEMO_QUESTIONS,size,call_LLM))
    t1= time.perf_counter()
    finalSeconds = t1-t0
    print(f"batch size {size:>2}: {len(responses)} answers in {finalSeconds:4.1f} s")



