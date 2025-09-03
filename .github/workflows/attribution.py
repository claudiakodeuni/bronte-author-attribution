# Command-line interface specification for docopt.
# This triple-quoted string describes how to run the script, 
# the available commands, options, and arguments. 

"""Authorship Attribution

Usage:
  attribution.py --words <filename>
  attribution.py --chars=<n> <filename>
  attribution.py (-h | --help)
  attribution.py --version

Options:
  -h --help     Show this screen.
  --version     Show version.
  --words
  --chars=<n>  Length of char ngram.

"""

import sys 
import os
import math
from utils import process_document_words, process_document_ngrams, get_documents, extract_vocab, top_cond_probs_by_author
from docopt import docopt

# Function to count the total number of documents
# It returns the length of the documents dictionary, which contains all authors and their documents.
def count_docs(documents):
    return len(documents) # documents is a dictionary with the author, number of words...

# Function to count the number of documents in a specific class
def count_docs_in_class(documents, c):
    count=0
    for values in documents.values():
        if values[0] == c:
            count+=1
    return count 

# Function to concatenate the text of all documents in a specific class
# It creates a dictionary where keys are words and values are their counts in that class
def concatenate_text_of_all_docs_in_class(documents,c):
    words_in_class = {}
    for d,values in documents.items():
        if values[0] == c:
            words_in_class.update(values[2])
    return words_in_class

# Function to train the Naive Bayes classifier
# It calculates the prior probabilities and conditional probabilities for each class
def train_naive_bayes(classes, documents):
    vocabulary = extract_vocab(documents)
    conditional_probabilities = {}
    for t in vocabulary: 
        conditional_probabilities[t] = {}
    priors = {}
    print("\n\n***\nCalculating priors and conditional probabilities for each class...\n***")
    for c in classes:
         priors[c] = count_docs_in_class(documents,c) / count_docs(documents) # Compute prior probability for class c
         print("\nPrior for",c,priors[c])
         class_size = count_docs_in_class(documents, c)
         print("In class",c,"we have",class_size,"document(s).")
         words_in_class = concatenate_text_of_all_docs_in_class(documents,c)
         #print(c,words_in_class)
         print("Calculating conditional probabilities for the vocabulary.")
         denominator = sum(words_in_class.values())
         for t in vocabulary: # Compute conditional probabilities (likelihoods) of each feature, with smoothing parameter alpha
             if t in words_in_class:
                 conditional_probabilities[t][c] = (words_in_class[t] + alpha) / (denominator * (1 + alpha))
                 #print(t,c,words_in_class[t],denominator,conditional_probabilities[t][c])
             else:
                 conditional_probabilities[t][c] = (0 + alpha) / (denominator * (1 + alpha))
    return vocabulary, priors, conditional_probabilities


# Function to apply Naive Bayes classification on a test document
def apply_naive_bayes(classes, vocabulary, priors, conditional_probabilities, test_document):
    scores = {}
    if feature_type == "chars":
        author, doc_length, words = process_document_ngrams(test_document,ngram_size)
    elif feature_type == "words":
        author, doc_length, words = process_document_words(test_document)
    for c in classes:
        scores[c] = math.log(priors[c]) #logarithm with which we add instead of multiply in order to make numbers bigger
        for t in words:
            if t in conditional_probabilities:
                for i in range(words[t]):
                    scores[c] += math.log(conditional_probabilities[t][c])
    print("\n\nNow printing scores in descending order:")
    for author in sorted(scores, key=scores.get, reverse=True):
        print(author,"score:",scores[author])


# Main function to run the script
if __name__ == '__main__':
    arguments = docopt(__doc__, version='Authorship Attribution 1.1')

    if arguments["--words"]:
        feature_type = "words"
        ngram_size = -1
    if arguments["--chars"]:
        feature_type = "chars"
        ngram_size = int(arguments["--chars"])

    testfile = arguments["<filename>"]

    alpha = 0.1 # Smoothing parameter for Naive Bayes
    classes = ["Charlotte", "Emily", "Anne"]
    documents = get_documents(feature_type, ngram_size)

    vocabulary, priors, conditional_probabilities = train_naive_bayes(classes, documents)

    for author in classes:
        print("\nBest features for",author)
        top_cond_probs_by_author(conditional_probabilities, author, 10)

    apply_naive_bayes(classes, vocabulary, priors, conditional_probabilities, testfile)

    # Why isn’t this inside a defined function?
    # Because it acts as the main entry point for the script.
    # It’s not inside a defined function because it’s meant to run automatically
    # This part runs the main program when you run the script.
    # It reads inputs, trains the model, and tests it all in one place.
