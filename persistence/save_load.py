import json
import os

def save(data, file_path):
    with open(file_path, "w") as f:
        json.dump(data, f, indent=4)


def load(file_path):
    if not os.path.exists(file_path):
        return {} 
    with open(file_path, "r") as f:
        return json.load(f)