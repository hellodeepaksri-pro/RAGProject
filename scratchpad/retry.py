
from openai import APIConnectionError, InternalServerError, RateLimitError
import time, asyncio, sqlite3
import helpers as h
from openai import AsyncOpenAI
from dotenv import load_dotenv
import helpers as h

load_dotenv()    # reads ../.env if there is one; a key already set wins
MODEL = "gpt-4o-mini"
client = AsyncOpenAI()

# Below tuple TEMPORARY_ERRORS, acts as a whitelist of retryable errors.
# When except TEMPORARY_ERRORS as error: runs, 
# Python checks if the raised error matches any of these three OpenAI network/server errors.
#If any other error occurs (like ValueError), Python skips the except block and crashes/raises immediately.

TEMPORARY_ERRORS = (
    APIConnectionError,
    RateLimitError,
    InternalServerError,
)


def seconds_since(start_time):
    return time.perf_counter() - start_time


async def run_with_retry(async_function, argument, max_attempts=3):
    start_time = time.perf_counter()

    #range(1, max_attempts+1) generates [1, 2, 3].  -> meaning 3 attempts

    #• await async_function(argument) 
    # runs  target function (flaky_api_call("What is RAG?")).
    #• If it succeeds on Attempt 0, 1, or 1, then it returns result immediately,
    # exits the loop and sends the answer back to asyncio.run(...).
    # Logging: Calculates how long it has been since the function started (elapsed) and prints 
    #• Checking if we're out of tries:
	#• On Attempt 1: 1 == 3 is False → continues to sleep.
	#• On Attempt 2: 2 == 3 is False → continues to sleep.
	#• On Attempt 3: 3 == 3 is True → executes raise, 
    # which re-throws the exact same error out of run_with_retry so the caller knows all retries failed.

    for attempt_number in range(1, max_attempts+1):
        try:
            result = await async_function(argument)
            return result

        except TEMPORARY_ERRORS as error:
            elapsed = seconds_since(start_time)
            print(f"  [t={elapsed:.1f}s] Attempt {attempt_number} failed: {error}")

            is_last_attempt = (attempt_number == max_attempts)
            if is_last_attempt:
                raise

            wait_seconds = 2 ** (attempt_number - 1)
            await asyncio.sleep(wait_seconds)

# ==========================================
# Scenario 1: Temporary failure (succeeds on 3rd try)
# ==========================================
print("--- 1. A temporary failure that eventually succeeds ---")
start_time = time.perf_counter()

flaky_api_call = h.make_flaky(2)
reply = asyncio.run(run_with_retry(flaky_api_call, "What is RAG?"))

elapsed = seconds_since(start_time)
print(f"  [t={elapsed:.1f}s] Succeeded: {reply.text[:40]}")


# ==========================================
# Scenario 2: Persistent failure (fails all 3 tries)
# ==========================================
print("\n--- 2. A failure that doesn't go away ---")
start_time = time.perf_counter()

broken_api_call = h.make_flaky(3)

try:
    asyncio.run(run_with_retry(broken_api_call, "What is RAG?"))
except h.FakeLLMError as error:
    elapsed = seconds_since(start_time)
    print(f"  [t={elapsed:.1f}s] Gave up after max attempts: {error}")


# ==========================================
# Scenario 3: Permanent failure (not retried)
# ==========================================
print("\n--- 3. A failure that waiting can't fix ---")


async def bad_request(question):
    await asyncio.sleep(0.1)
    raise ValueError("Bad request: the same input fails the same way every time")


start_time = time.perf_counter()

try:
    asyncio.run(run_with_retry(bad_request, "What is RAG?"))
except ValueError as error:
    elapsed = seconds_since(start_time)
    print(f"  [t={elapsed:.1f}s] Failed immediately (not retried): {error}")


# SQLite 

