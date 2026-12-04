# Week 5 at a Glance 

In a serious company, code without tests is not considered done. This week you write a
real test suite with pytest, try TDD, mock the network - and then step into concurrency
with asyncio, understanding when threads vs async is the right call.
Learning Objectives
By the end of this week you will be able to:

• Write tests with pytest: asserts, fixtures, parametrize, conftest.py.

• Isolate external dependencies using mocks (unittest.mock).

• Experience TDD: watch a test fail (RED), make it pass (GREEN), refactor.

• Refactor code to make it testable.

• Compare threads vs asyncio vs multiprocessing - and justify the choice.

• Write concurrent HTTP calls with httpx.AsyncClient + asyncio.gather.

# Topics to Review

Topic What to cover
pytest essentials       plain asserts, fixtures, parametrize, conftest.py, running & output

Mocks       unittest.mock, patching, fake HTTP responses, pytest-mock / responses

TDD cycle        RED-GREEN-REFACTOR, writing the test first on purpose

Testable design      dependency injection, pure functions, separating I/O from logic

Concurrency models       threads vs asyncio vs multiprocessing; I/O-bound vs CPU-bound

async in practice        async/await, async with, asyncio.gather, httpx.AsyncClient

## Study Material (free, in English)

Suggested sources - use them to unblock concepts, then spend your time building. The lab is
what counts.

Resource Link
pytest - official docs docs.pytest.org

Real Python - Effective pytest realpython.com/pytest-python-testing

unittest.mock - official docs docs.python.org/3/library/unittest.mock.html

Real Python - Async IO in Python realpython.com/async-io-python

asyncio - official docs docs.python.org/3/library/asyncio.html

Real Python - Threading in Python realpython.com/intro-to-python-threading