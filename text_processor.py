import re
from nltk.corpus import stopwords

stop_words = set(stopwords.words("english"))

def tokenize(text):
    text = text.lower()
    
    words = re.findall(r'\b[a-z0-9]+\b', text)
    
    return [
        word for word in words
        if word not in stop_words
    ]

