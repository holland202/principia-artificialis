"""Client shared by the local generator entry points."""

import json
import urllib.request


def chat_generator(endpoint, model):
    def generate(prompt):
        body = {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0}
        request = urllib.request.Request(endpoint, json.dumps(body).encode(),
                                         {"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=120) as response:
            return json.load(response)["choices"][0]["message"]["content"]
    return generate
