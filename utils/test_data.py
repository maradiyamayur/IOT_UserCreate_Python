import json
import os

def get_all_users():
    """Reads multiple user records from test_data.json"""
    json_path = os.path.join(os.path.dirname(__file__), "test_data.json")
    with open(json_path, "r") as f:
        data = json.load(f)
    return data["users"]




