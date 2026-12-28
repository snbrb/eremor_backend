import re

# Pattern	Meaning
# \w+	One or more word characters
# -\w+	Hyphen followed by word characters
# (?:...)	Non-capturing group
# "*"	Zero or more repetitions

def document_frequency(
    documents: list[str],
    term: str
) -> int:
    ...


def normalized_tf(document: str, term: str) -> float:
    if document.count == 0: 
        raise ValueError("document length is 0")
    return term_frequency(document, term ) / len(tokenize(document))


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+(?:-\w+)*", text.lower())


def term_frequency(document: str, term: str) -> int:
    return tokenize(document).count(term.lower())

if __name__ == "__main__":


    a = "python python java java"
    b = "python is a programming language"
    c = "python python python"
    result = normalized_tf(document=a, term="python")
    print(result)
    result = normalized_tf(document=b, term="python")
    print(result)
    result = normalized_tf(document=c, term="python")
    print(result)