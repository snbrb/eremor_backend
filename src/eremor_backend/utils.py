import math

def dot_product(a: list[float], b: list[float]) -> float:
    norm_a = normalize(a)
    norm_b = normalize(b)

    #validate both vectors have the same length
    if len(norm_a) != len(norm_b):
        raise ValueError("Vectors must be of the same length")
    
    #dot product of two vectors
    result = 0.0

    #use zip to iterate over both vectors simultaneously for better readability and performance
    for x, y in zip(norm_a, norm_b):
        result += x * y
    return result


def magnitude(a: list[float]) -> float:
    #magnitude of a vector
    result = 0.0
    for x in a:
        result += x ** 2
        #use math sqrt instead of **0.5 for better performance and readability
    return math.sqrt(result)


def normalize(a: list[float]) -> list[float]:
    #normalize a vector
    mag = magnitude(a)
    if mag == 0:
        raise ValueError("Cannot normalize a zero vector")
    return [x / mag for x in a]

def cosine_similarity(a: list[float], b: list[float]) -> float:
    #cosine similarity of two vectors
    dot_prod = dot_product(a, b)
    mag_a = magnitude(a)
    mag_b = magnitude(b)

    #check for zero magnitude to avoid division by zero
    if mag_a == 0 or mag_b == 0:
        raise ValueError("One or both vectors have zero magnitude, cannot compute cosine similarity")
    return dot_prod / (mag_a * mag_b)


def euclidean_distance(a: list[float], b: list[float]) -> float:
    #validate both vectors have the same length
    if len(a) != len(b):
        raise ValueError("Vectors must be of the same length")
    
    #euclidean distance between two vectors
    result = 0.0
    for x, y in zip(a, b):
        result += (x - y) ** 2
    return math.sqrt(result)

# a = [1.0, 2.0]
# b = [100.0, 200.0]
# c = [1.0, 3.0]
# #d = [1.0, 2.0, 3.0]

# """
# a.b / (||a|| * ||b||)

# """

# norm_a = normalize(a)
# norm_b = normalize(b)
# norm_c = normalize(c)

# print(norm_a)
# print(norm_b)
# print(norm_c)


# print("Cosine Similarity:")
# print('Cosine Similarity of a and b:', cosine_similarity(norm_a, norm_b))  # Expected: 1.0
# print('Cosine Similarity of a and c:', cosine_similarity(norm_a, norm_c))  # Expected: -1.0
# print("\n\n\n\n Euclidean Distance:")
# print('Euclidean Distance of a and b:', euclidean_distance(norm_a, norm_b))  # Expected: 223.606797749979
# print('Euclidean Distance of a and c:', euclidean_distance(norm_a, norm_c))  # Expected: 2.23606797749979