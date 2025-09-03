import os

# Load and process all training documents, extracting either words or character n-grams + n-grams size.
def get_documents(feature_type,ngram_size):
    documents = {} 
    files = [os.path.join('./data/training/', f) for f in os.listdir('./data/training/') if os.path.isfile(os.path.join('./data/training/', f))] #Get full paths of all files (excluding directories) in the training data folder
    for f in files:
        if feature_type == "chars":
            author, doc_length, words = process_document_ngrams(f,ngram_size)
        elif feature_type == "words":
            author, doc_length, words = process_document_words(f)
        documents[f] = [author, doc_length, words] # file path as key and a list (including author, doc_lenght and words_dict) as a value 
    return documents


# # Extracts all words/n-grams from all documents into a single list
def extract_vocab(documents): # Takes the dictionary "documents" as a parameter
    vocabulary = [] 
    for values in documents.values():
        vocabulary += list(values[2].keys()) #values[2] is the words_dict
    #print("First 20 words in the vocabulary:",vocabulary[:20]) # This is for debugging, to check what words got added
    return vocabulary

def process_document_words(filename):
    words={}
    doc_length = 0
    f=open(filename,'r', encoding='utf-8')
    c = 0 # Counter for the first line, which contains the author
    for l in f:
        l=l.rstrip('\n')
        if c < 1: #  # First line: extract the author name
            #print(l)
            author = l.replace("#Author: ","")
        else: # Process the rest of the lines to extract words
            for w in l.split():
                if w in words:
                    words[w]+=1
                else:
                    words[w]=1
                doc_length += 1
        c+=1 # Increment the counter for each line processed
    f.close()
    return author, doc_length, words


# Processes a document to extract n-grams of a specified size (n) and returns the author, document length, and n-grams dictionary.
def process_document_ngrams(filename, n):
    ngrams={}
    doc_length = 0
    f=open(filename,'r', encoding='utf-8')
    c = 0
    for l in f:
        l=l.rstrip('\n')
        if c < 1:
            #print(l)
            author = l.replace("#Author: ","")
        else:
            for i in range(len(l)-n+1):
                ngram=l[i:i+n]
                if ngram in ngrams:
                    ngrams[ngram]+=1
                else:
                    ngrams[ngram]=1
                doc_length += 1
        c+=1
    f.close()
    return author, doc_length, ngrams


# Prints the top n terms with highest conditional probabilities for a given author
def top_cond_probs_by_author(conditional_probabilities,author,n):
    cps = {}
    for term,probs in conditional_probabilities.items():
        cps[term] = probs[author]
    
    c = 0
    for term in sorted(cps, key=cps.get, reverse=True):
        if c < n:
            print(c,term,"score:",cps[term])
            c+=1
        else:
            break
        
