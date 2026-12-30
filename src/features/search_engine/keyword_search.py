import re
import math

# Pattern	Meaning
# \w+	One or more word characters
# -\w+	Hyphen followed by word characters
# (?:...)	Non-capturing group
# "*"	Zero or more repetitions

STOPWORDS = frozenset({
    "a", "an", "the",
    "is", "am", "are", "was", "were", "be", "been", "being",
    "and", "of", "as", "at", "by",
    "this", "that", "these", "those",
    "has", "have", "had",
})

STOPWORDS = STOPWORDS.union({"to", "in", "for"})

def tf_idf(
    document: str,
    documents: list[str],
    term: str
) -> float:
    # tf x idf
    return ( 
            normalized_tf(document, term ) * 
            inverse_document_frequency(documents, term )
         )

def score_document(
    document: str,
    documents: list[str],
    query: str
) -> float:
   return sum(
        tf_idf(document, documents, term)
        for term in tokenize(query)
    )


def document_frequency(
    documents: list[str],
    term: str
) -> int:
    return sum(
        1 for document in documents
        if term.lower() in tokenize(document)
    )

def inverse_document_frequency(
    documents: list[str],
    term: str
) -> float:
    n = len(documents)
    df = document_frequency(documents, term)

    return math.log((n + 1) / (df + 1))

def normalized_tf(document: str, term: str) -> float:
    tokens = tokenize(document)

    if not tokens:
        return 0.0

    return tokens.count(term.lower()) / len(tokens)


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())   
    return [w for w in words if w not in STOPWORDS]


def term_frequency(document: str, term: str) -> int:
    return tokenize(document).count(term.lower())




# - Use enumerate() to obtain document IDs.
# - Use our tokenize() function.
# - Use a set to prevent duplicate document IDs.
# - Consider dict.setdefault().
def build_inverted_index(documents: list[str]) -> dict[str, dict[int, int]]:
    index: dict[str, dict[int, int]] = {}

    for doc_id, document in enumerate(documents):
        for word in tokenize(document):
            postings = index.setdefault(word, {})
            postings[doc_id] = postings.get(doc_id, 0) + 1

    return index


def calculate_document_lengths(
    documents: list[str]
) -> dict[int, int]:
    documents_length :  dict[int, int] = {}
    for index, doc in enumerate(documents):
        documents_length[index] = len(tokenize(doc))

    return documents_length

def average_document_length(document_lengths: dict[int, int]) -> float:
    if not document_lengths:
        return 0.0
    return sum(document_lengths.values()) / len(document_lengths)


def length_normalization(
    document_length: int,
    avgdl: float,
    b: float = 0.75
) -> float:
    # L = 1 - b + b * (dl / avgdl)
    if avgdl <= 0:
        raise ValueError("avgdl must be greater than 0")
    return 1 - b + b * (document_length / avgdl)


def saturated_tf(
    tf: int,
    document_length: int,
    avgdl: float,
    k1: float = 1.5,
    b: float = 0.75
) -> float:
    if tf == 0:
        return 0.0
    # S(TF) = TF * (k1 + 1) / (TF + k1 * L)
    L = length_normalization(document_length, avgdl, b)
    return (tf * (k1 + 1)) / (tf + k1 * L)


def bm25_idf(
    total_documents: int,
    document_frequency: int
) -> float:
    # IDF = ln((N - df + 0.5) / (df + 0.5) + 1), the +1 keeps it positive
    if not 0 <= document_frequency <= total_documents:
        raise ValueError("document_frequency must be between 0 and total_documents")
    return math.log(
        (total_documents - document_frequency + 0.5) / (document_frequency + 0.5) + 1
    )


def bm25_term_score(
    tf: int,
    df: int,
    total_documents: int,
    document_length: int,
    avgdl: float,
    k1: float = 1.5,
    b: float = 0.75
) -> float:
    return bm25_idf(total_documents, df) * saturated_tf(
        tf, document_length, avgdl, k1, b
    )


class BM25SearchEngine:

    def __init__(
        self,
        documents: list[str],
        k1: float = 1.5,
        b: float = 0.75
    ):
        self.documents = documents.copy()
        self.k1 = k1
        self.b = b

        self.total_documents = len(documents)

        self.index = build_inverted_index(documents)

        self.document_lengths = calculate_document_lengths(
            documents
        )

        self.avgdl = average_document_length(
            self.document_lengths
        )


    def get_candidates(self, query: str) -> set[int]:
        query_tokenize = tokenize(query)
        candidates: set[int] = set()

        for token in query_tokenize:
            if token in self.index:
                # .keys() grabs the document IDs (e.g., 1 from {1: 2})
                candidates.update(self.index[token].keys())

        return candidates


    def score_document(
    self,
    doc_id: int,
    query: str
) -> float:
         document_length = self.document_lengths[doc_id]
         score = 0.0

         for token in tokenize(query):
            postings = self.index.get(token, {})

            tf = postings.get(doc_id, 0)
            if tf == 0:
                continue
            df = len(postings)

            score += bm25_term_score(
                tf,
                df,
                self.total_documents,
                document_length,
                self.avgdl,
                self.k1,
                self.b,
            )

         return score


# 1. Get candidate document IDs.
# 2. Calculate the score for each candidate.
# 3. Store the document and its score as a tuple.
# 4. Sort by score in descending order.
# 5. Return the top k results.

    def search(
    self,
    query: str,
    top_k: int = 3
) -> list[tuple[str, float]]:

        candidates = self.get_candidates(query)
        searched: list[tuple[str, float]] = []

        for doc_id in candidates:
            score = self.score_document(doc_id, query)
            searched.append((self.documents[doc_id], score))

        searched.sort(key=lambda x: x[1], reverse=True)

        return searched[:top_k]




if __name__ == "__main__":

    documents = [
        "python python python backend",
        "react react frontend",
        "python fastapi backend"
    ]

    print(tokenize("introduction to the python programming as well as typescript"))

    engine = BM25SearchEngine(documents)
    engine = BM25SearchEngine(documents)

    print(engine.search("python backend"))
    print(engine.search("react frontend"))
    print(engine.search("flutter"))

    # print(engine.index)
    # print(engine.document_lengths)
    # print(engine.avgdl)
    