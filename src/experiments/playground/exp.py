import numpy as np
from  features.search_engine.utils import dot_product, cosine_similarity, magnitude, normalize, euclidean_distance

def calculate_centroid(vectors: np.ndarray) -> np.ndarray:
    return np.mean(vectors, axis=0)


def find_nearest_centroid(
    vector: np.ndarray,
    centroids: np.ndarray
) -> int:
    distances = np.linalg.norm(centroids - vector, axis=1)
    return int(np.argmin(distances))



def initialize_centroids(
    vectors: np.ndarray,
    k: int
) -> np.ndarray:
        
    rng = np.random.default_rng(42)
    indices = rng.choice(len(vectors), size=k, replace=False)
    return vectors[indices]

def assign_clusters(
    vectors: np.ndarray,
    centroids: np.ndarray
) -> np.ndarray:

    return np.array([
        find_nearest_centroid(vector, centroids)
        for vector in vectors
    ])





def main():
        
    vectors = np.array([
        [1.0, 2.0],
        [2.0, 1.0],
        [2.0, 3.0],
        [8.0, 9.0],
        [9.0, 8.0],
        [9.0, 10.0]
    ])

    centroids = np.array([
        [1.0, 2.0],
        [8.0, 9.0]
    ])

    labels = assign_clusters(vectors, centroids)
    #labels represent the index of each vector 
    print("Centroid Calculation Example:", labels)

if __name__ == "__main__":
    main()