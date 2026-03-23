from utils.idea_utils import normalize_idea, generate_idea_hash


def get_idea_identity(idea: str):
    """
    Normalize idea + generate consistent hash
    """

    if not idea or not idea.strip():
        raise ValueError("Invalid idea input")

    normalized = normalize_idea(idea)
    idea_hash = generate_idea_hash(normalized)

    return normalized, idea_hash