import json

def load_config(path="./config.json"):
    with open(path, 'r') as file:
        config = json.load(file)

    port = config["server"]["port"]
    if not isinstance(port, int) or not 1 <= port <= 65535:
        raise ValueError("invalid server port")

    return config