import re
import math

# Pattern	Meaning
# \w+	One or more word characters
# -\w+	Hyphen followed by word characters
# (?:...)	Non-capturing group
# "*"	Zero or more repetitions


def tf_idf(
    document: str,
    documents: list[str],
    term: str
) -> float:
    ...

    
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
    if document.count == 0: 
        raise ValueError("document length is 0")
    return term_frequency(document, term ) / len(tokenize(document))



def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+(?:-\w+)*", text.lower())


def term_frequency(document: str, term: str) -> int:
    return tokenize(document).count(term.lower())

if __name__ == "__main__":

    documents = [
        "python python python",
        "python is popular",
        "java is popular"
    ]

    a = "python python java java"
    b = "python is a programming language"
    c = "python python python"
    result = normalized_tf(document=a, term="python")
    print(result)
    result = normalized_tf(document=b, term="python")
    print(result)
    result = normalized_tf(document=c, term="python")
    print(result)