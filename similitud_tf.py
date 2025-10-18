from math import sqrt
__all__ = ["dice", "jaccard", "overlap", "cosine"]

def dice(A, B):
    """Calculate the Dice coefficient between two normalized frequency dictionaries."""
    numerator = 0
    denominator = 0
    for key, value in A.items():
        if key not in B:
            denominator += value
        else:
            numerator += min(value, B[key])
            denominator += value + B[key]

    for key, value in B.items():
        if key not in A:
            denominator += value

    return (2.0 * numerator) / denominator if denominator > 0 else 0.0

def jaccard(A, B):
    """Calculate the Jaccard coefficient between two normalized frequency dictionaries."""
    numerator = 0
    denominator = 0
    for key, value in A.items():
        if key not in B:
            denominator += value
        else:
            numerator += min(value, B[key])
            denominator += max(value, B[key])

    for key, value in B.items():
        if key not in A:
            denominator += value

    return numerator / denominator if denominator > 0 else 0.0

def overlap(A, B):
    """Calculate the Overlap coefficient between two normalized frequency dictionaries."""
    numerator = 0
    min_size = min(sum(A.values()), sum(B.values()))
    for key, value in A.items():
        if key in B:
            numerator += min(value, B[key])

    return numerator / min_size if min_size > 0 else 0.0

def cosine(A, B):
    """Calculate the Cosine similarity between two normalized frequency dictionaries."""
    numerator = 0
    sumA = 0
    sumB = 0
    for key, value in A.items():
        sumA += value * value
        if key in B:
            numerator += value * B[key]

    for key, value in B.items():
        sumB += value * value

    return numerator / (sqrt(sumA) * sqrt(sumB)) if (sumA > 0 and sumB > 0) else 0.0