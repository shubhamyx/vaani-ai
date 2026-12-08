"""
Simulates a call: a customer (Hindi) sends your clip, a driver (Kannada) receives it.
Start the server first, then from backend/:  python test_ws.py clip.ogg
"""
import asyncio
import base64
import json
import sys

import websockets

URL = "ws://localhost:8000/ws/TEST1"


async def main(path: str) -> None:
    async with websockets.connect(f"{URL}?role=driver&lang=kn-IN&name=Ravi") as driver, \
               websockets.connect(f"{URL}?role=customer&lang=hi-IN&name=Amit") as customer:

        print("driver   <-", json.loads(await driver.recv())["type"])    # welcome
        print("customer <-", json.loads(await customer.recv())["type"])  # welcome

        with open(path, "rb") as f:
            await customer.send(f.read())  # binary frame = voice clip
        print("customer -> sent clip")

        # Read the driver's messages until the translated voice arrives.
        while True:
            msg = json.loads(await driver.recv())
            if msg["type"] == "heard":
                print(f"driver   <- heard: {msg['translated']}")
                print(f"           timings: {msg['timings']}")
                with open("heard.wav", "wb") as f:
                    f.write(base64.b64decode(msg["audio_b64"]))
                print("           saved heard.wav")
                break
            print("driver   <-", msg["type"])


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))  