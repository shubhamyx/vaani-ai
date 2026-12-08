import asyncio
import base64
import json
import os
import sys

import websockets

KEY = os.environ.get("VAANI_KEY", "")
URL = "ws://localhost:8000/ws/TEST1"


async def main(path: str) -> None:
    headers = {"x-api-key": KEY}  # server-to-server style: key in a header
    async with websockets.connect(f"{URL}?role=driver&lang=kn-IN&name=Ravi", additional_headers=headers) as driver, \
               websockets.connect(f"{URL}?role=customer&lang=hi-IN&name=Amit", additional_headers=headers) as customer:

        first = json.loads(await driver.recv())
        if first["type"] == "error":
            print("REJECTED:", first["message"])
            return
        print("driver   <-", first["type"])
        print("customer <-", json.loads(await customer.recv())["type"])

        with open(path, "rb") as f:
            await customer.send(f.read())
        print("customer -> sent clip")

        while True:
            msg = json.loads(await driver.recv())
            if msg["type"] == "heard":
                print(f"driver   <- heard: {msg['translated']}")
                print(f"           timings: {msg['timings']}")
                with open("heard.wav", "wb") as f:
                    f.write(base64.b64decode(msg["audio_b64"]))
                break
            print("driver   <-", msg["type"])


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
