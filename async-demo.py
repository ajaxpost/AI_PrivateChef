
import asyncio
import time


async def hello_word():
    print("hello word")
    return "hello word return result"

c = hello_word()

print(c)
asyncio.run(c)


print("运行结束了")


def my_generator():
    yield "a"
    yield "b"

for i in my_generator():
    print(i)
    time.sleep(1)