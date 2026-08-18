import os

def langsmith_enabled():
    return bool(os.getenv("LANGSMITH_API_KEY"))