from math import sqrt


__all__ = [
    "dice_coefficient",
    "jaccard_coefficient",
    "cosine_similarity",
    "overlap_coefficient"
]


def dice_coefficient(stem1, stem2):
    """Calculate the Dice coefficient between two texts."""
    set1 = set(stem1)
    set2 = set(stem2)
    intersection = len(set1.intersection(set2))
    return (2.0 * intersection) / (len(set1) + len(set2)) if (len(set1) + len(set2)) > 0 else 0.0

def jaccard_coefficient(stem1, stem2):
    """Calculate the Jaccard coefficient between two texts."""
    set1 = set(stem1)
    set2 = set(stem2)
    intersection = len(set1.intersection(set2))
    union = len(set1.union(set2))
    return intersection / union if union > 0 else 0.0

def cosine_similarity(stem1, stem2):
    """Calculate the Cosine similarity between two texts."""
    set1 = set(stem1)
    set2 = set(stem2)
    intersection = len(set1.intersection(set2))
    return intersection / (sqrt(len(set1)) * sqrt(len(set2))) if (len(set1) > 0 and len(set2) > 0) else 0.0

def overlap_coefficient(stem1, stem2):
    """Calculate the Overlap coefficient between two texts."""
    set1 = set(stem1)
    set2 = set(stem2)
    intersection = len(set1.intersection(set2))
    smaller_set_size = min(len(set1), len(set2))
    return intersection / smaller_set_size if smaller_set_size > 0 else 0.0