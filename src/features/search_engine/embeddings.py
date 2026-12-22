from sentence_transformers import SentenceTransformer
from .utils import magnitude, normalize, cosine_similarity, euclidean_distance, dot_product 

transformer_model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2",
        local_files_only=True
    )

def get_embeddings(sentences: list[str]) -> list[list[float]]:
    embeddings = transformer_model.encode(
        sentences,
        normalize_embeddings=True
    )
    return embeddings.tolist()


# test function to get embeddings for a list of sentences and print 
# their magnitudes, cosine similarities, and dot products
def get_embedding_test() ->  list[list[float]]:
    # test sentences
    sentences = [
            "I love programming",
            "I enjoy software development",
            "I like cooking chicken"
        ];
    
    embeddings = get_embeddings(sentences)

    print(embeddings)
    a = embeddings[0]
    b = embeddings[1]
    c = embeddings[2]

    print(magnitude(a))
    print(magnitude(b))
    print(magnitude(c))

    print(cosine_similarity(a, b))
    print(cosine_similarity(a, c))

    print(dot_product(a, b))
    print(dot_product(a, c))
    return embeddings


def main():
    get_embedding_test()


if __name__ == "__main__":
    main()