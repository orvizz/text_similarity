from textblob import TextBlob
from textblob import Word
from textblob import Word
import nltk
import shutil
import similitud_tf
import similitud_textos
from pathlib import Path
import json

CORPUS_FILE = "cran-1400.txt"
QUERIES_FILE = "cran-queries.txt"
STRATEGY = "tf"  # Options: 'tf', 'set'

TYPE = "stems"  # Options: 'tokens', 'lemmas', 'stems'


def load_corpus(file_path):
    """Load a corpus from a TSV-like file.

    Each line must have:  <id>\t<text>

    Args:
        file_path (str | Path): Path to the corpus file.

    Returns:
        dict[str, str]: Mapping {doc_id: raw_text}.
    """
    corpus = {}
    with open(file_path, "r", encoding="utf-8") as file:
        lines = file.readlines()
        for line in lines:
            parts = line.strip().split("\t")
            if len(parts) == 2:
                corpus[parts[0].strip()] = parts[1]
    return corpus


def load_queries(file_path):
    """Load queries from a TSV-like file.

    Each line must have: <id...>\t<text>.
    The id part is split by spaces and the first two tokens are concatenated.

    Args:
        file_path (str | Path): Path to the queries file.

    Returns:
        dict[str, str]: Mapping {query_id: raw_query_text}.
    """
    queries = {}
    with open(file_path, "r", encoding="utf-8") as file:
        lines = file.readlines()
        for line in lines:
            parts = line.strip().split("\t")
            if len(parts) == 2:
                identifier = parts[0].strip().split()
                queries[identifier[0] + identifier[1]] = parts[1]
    return queries


def process_corpus():
    """Load and preprocess the corpus defined by CORPUS_FILE.

    Returns:
        dict[str, dict]: Mapping {id: processed_representation}.
    """
    corpus = load_corpus(CORPUS_FILE)
    return process_text(corpus)


def process_queries():
    """Load and preprocess the queries defined by QUERIES_FILE.

    Returns:
        dict[str, dict]: Mapping {id: processed_representation}.
    """
    queries = load_queries(QUERIES_FILE)
    return process_text(queries)


def process_text(body):
    """Tokenize, filter, lemmatize and stem each text in a mapping.

    Args:
        body (dict[str,str]): Mapping {id: raw_text}.

    Returns:
        dict[str, dict]: For each id returns a dict with keys:
            - 'original': raw text
            - 'tokens': filtered tokens
            - 'lemmas': token lemmas
            - 'stems': token stems
    """
    body_processed = {}
    for id, text in body.items():
        blob = TextBlob(text)
        tokens = blob.words.lower()
        filtered_tokens = [word for word in tokens if word not in stop_words]
        lemmas = [Word(word).lemmatize() for word in filtered_tokens]
        stems = [Word(word).stem() for word in filtered_tokens]
        body_processed[id] = {
            "original": text,
            "tokens": list(filtered_tokens),
            "lemmas": lemmas,
            "stems": stems,
        }
    return body_processed


def compare_query_with_text(corpusID, queryID, corpus, queries):
    """Compute similarity coefficients between one corpus text and one query.

    Args:
        corpusID (str): Key of the text in corpus.
        queryID (str): Key of the query in queries.
        corpus (dict): Processed corpus mapping.
        queries (dict): Processed queries mapping.

    Returns:
        dict[str, dict]: {"tf":{...}, "set":{...}} with coefficient names and values.
    """
    text_stems = corpus[corpusID][TYPE]
    query_stems = queries[queryID][TYPE]
    strategies = ["tf", "set"]
    results = {}
    for strategy in strategies:
        results[strategy] = calculate_coefficients(text_stems, query_stems, strategy)
    return results


def obtain_ranking_for_query(queryID, corpus, queries):
    """Compute ranking of all corpus texts for a single query using all strategies and measures.

    Args:
        queryID (str): Query identifier.
        corpus (dict): Preprocessed corpus mapping.
        queries (dict): Preprocessed queries mapping.

    Returns:
        dict[str, dict[str, list[tuple[str, float]]]]:
            Double dict {strategy:{measure:[(corpusID,score),...]}} sorted desc by score.
    """
    query_stems = queries[queryID][TYPE]
    strategies = ["tf", "set"]
    measures = ["Dice", "Jaccard", "Cosine", "Overlap"]
    rankings_by_measure = {"tf": {}, "set": {}}
    for strategy in strategies:
        rankings_by_measure[strategy] = {
            "Dice": [],
            "Jaccard": [],
            "Cosine": [],
            "Overlap": [],
        }
    for corpusID, text_data in corpus.items():
        text_stems = text_data[TYPE]
        for strategy in strategies:
            coefficients = calculate_coefficients(text_stems, query_stems, strategy=strategy)
            for measure in measures:
                rankings_by_measure[strategy][measure].append((corpusID, coefficients[measure]))
    # Sort each ranking by its coefficient, descending
    for measure in measures:
        for strategy in strategies:
            rankings_by_measure[strategy][measure] = sorted(
                rankings_by_measure[strategy][measure], key=lambda x: x[1], reverse=True
            )
        # Print the top 10 for each measure nicely
    for measure in measures:
        for strategy in strategies:
            print(f"\nTop 10 for {measure} coefficient with strategy {strategy}:")
            for i, (corpusID, score) in enumerate(rankings_by_measure[strategy][measure][:10], 1):
                print(f"{i}. Text ID: {corpusID}, Score: {score:.4f}")
    return rankings_by_measure


def calculate_coefficients(text, query, strategy=STRATEGY):
    """Calculate Dice, Jaccard, Cosine and Overlap given text and query token lists.

    Args:
        text (list[str]): Token/stem/lemma list of the text.
        query (list[str]): Token/stem/lemma list of the query.
        strategy (str): One of {"tf","set"} controlling frequency normalization.

    Returns:
        dict[str, float]: Mapping of coefficient name to value.
    """
    assert strategy in ["tf", "set"], "Invalid strategy specified."
    strategies = getStrategies(strategy)
    text_freq = {}
    query_freq = {}
    for word in text:
        text_freq[word] = text_freq.get(word, 0) + 1
    for word in query:
        query_freq[word] = query_freq.get(word, 0) + 1
    if strategy == "tf":
        for word in text_freq:
            text_freq[word] = text_freq[word] / len(text)
        for word in query_freq:
            query_freq[word] = query_freq[word] / len(query)
    return {
        "Dice": strategies["Dice"](text_freq, query_freq),
        "Jaccard": strategies["Jaccard"](text_freq, query_freq),
        "Cosine": strategies["Cosine"](text_freq, query_freq),
        "Overlap": strategies["Overlap"](text_freq, query_freq),
    }

def getStrategies(strategy):
    """Return the correct set of coefficient functions for a strategy.

    Args:
        strategy (str): Either "tf" or "set".

    Returns:
        dict[str, Callable]: Mapping {"Dice": fn, "Jaccard": fn, ...}.
    """
    if strategy == "tf":
        return {
            "Dice": similitud_tf.dice,
            "Jaccard": similitud_tf.jaccard,
            "Cosine": similitud_tf.cosine,
            "Overlap": similitud_tf.overlap,
        }
    elif strategy == "set":
        return {
            "Dice": similitud_textos.dice_coefficient,
            "Jaccard": similitud_textos.jaccard_coefficient,
            "Cosine": similitud_textos.cosine_similarity,
            "Overlap": similitud_textos.overlap_coefficient,
        }

if __name__ == "__main__":
    corpus = load_corpus(CORPUS_FILE)
    queries = load_queries(QUERIES_FILE)
    stop_words = set(nltk.corpus.stopwords.words("english"))
    corpus_processed = process_corpus()
    queries_processed = process_queries()
    #print(compare_query_with_text("I492", "I012", corpus_processed, queries_processed))
    
    out = Path("./out")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)

    for queryID in queries:
        print(f"\nRankings for Query ID: {queryID}")
        results = obtain_ranking_for_query(queryID, corpus_processed, queries_processed)
        path = out / f"{queryID}_results.json"
        ## filtrado de resultados a json solo guardado de los 10 primeros de cada categoría
        trimmed = {}
        for top_level, inner_dict in results.items():       # "tf", "set"
            trimmed[top_level] = {}
            for cat, ranking_list in inner_dict.items():    # "Dice", "Jaccard", ...
                trimmed[top_level][cat] = ranking_list[:10]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(trimmed, f, indent=4, ensure_ascii=False)


