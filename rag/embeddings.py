"""Small offline embedding: hashed bag of words. Swap in a real model if needed."""
import hashlib
import math
import re

DIMENSIONS = 512
STOPWORDS = set(
    "a an the is are was were be to of in on for and or with what how do does i my me "
    "can you your we our it this that from at by as please tell about".split()
)


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    # crude plural folding so "leaves" matches "leave"
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in words if w not in STOPWORDS]


def embed(text: str) -> list[float]:
    vector = [0.0] * DIMENSIONS
    for token in tokenize(text):
        index = int(hashlib.md5(token.encode()).hexdigest(), 16) % DIMENSIONS
        vector[index] += 1.0
    norm = math.sqrt(sum(v * v for v in vector))
    return [v / norm for v in vector] if norm else vector


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))
