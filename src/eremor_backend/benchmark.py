import time

import numpy as np

from eremor_backend.utils import dot_product

SIZES = [1_000, 10_000, 100_000]
D = 384
REPEATS = 3


def loop_custom(documents: list[list[float]], query: list[float]) -> list[float]:
    # A: Python loop with our custom dot_product()
    return [dot_product(document, query) for document in documents]


def loop_numpy(documents: np.ndarray, query: np.ndarray) -> list[float]:
    # B: Python loop with NumPy's @ operator
    return [document @ query for document in documents]


def matrix_vector(documents: np.ndarray, query: np.ndarray) -> np.ndarray:
    # C: single NumPy matrix-vector multiplication
    return documents @ query


def measure(function, documents, query):
    # Run a few times and keep the fastest, to reduce noise from other processes
    runs = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        scores = function(documents, query)
        end = time.perf_counter()
        runs.append((end - start, scores))
    return min(runs, key=lambda run: run[0])


def main():
    rng = np.random.default_rng(42)

    # Generate the data once; smaller sizes use the first n rows
    documents = rng.random((max(SIZES), D), dtype=np.float32)
    query = rng.random(D, dtype=np.float32)

    # dot_product() normalizes its inputs, so normalize up front to make
    # all three experiments compute the same scores
    documents /= np.sqrt(np.sum(documents**2, axis=1, keepdims=True))
    query /= np.sqrt(np.sum(query**2))

    for n in SIZES:
        matrix = documents[:n]

        # Convert to lists before timing, as dot_product() expects lists
        matrix_list = matrix.tolist()
        query_list = query.tolist()

        time_a, scores_a = measure(loop_custom, matrix_list, query_list)
        time_b, scores_b = measure(loop_numpy, matrix, query)
        time_c, scores_c = measure(matrix_vector, matrix, query)

        # float32 and Python floats differ slightly, so compare with a tolerance
        assert np.allclose(scores_a, scores_c, rtol=0, atol=1e-5), "A and C differ"
        assert np.allclose(scores_b, scores_c, rtol=0, atol=1e-5), "B and C differ"

        print(f"\n{n:,} vectors (scores match)")
        print(f"  A  custom loop    {time_a:.6f} s")
        print(f"  B  NumPy loop     {time_b:.6f} s")
        print(f"  C  matrix-vector  {time_c:.6f} s")
        print(f"  Speedup A -> B: {time_a / time_b:,.1f}x")
        print(f"  Speedup B -> C: {time_b / time_c:,.1f}x")
        print(f"  Speedup A -> C: {time_a / time_c:,.1f}x")


if __name__ == "__main__":
    main()
