import hashlib


def normalize_idea(idea: str) -> str:
    return idea.strip().lower()


def generate_idea_hash(idea: str) -> str:
    return hashlib.md5(normalize_idea(idea).encode()).hexdigest()