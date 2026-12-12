from nltk.tokenize import word_tokenize, sent_tokenize
import pickle
import spacy
import numpy as np

classifierMaturity = None
try:
    with open("maturity_classifier.pkl", "rb") as file:
        classifierMaturity = pickle.load(file)
except FileNotFoundError:
    pass

classifierEmotion = None
try:
    with open("emotion_classifier.pkl", "rb") as file:
        classifierEmotion = pickle.load(file)
except FileNotFoundError:
    pass

vectorizerMaturity = None
try:
    with open("maturity_vectorizer.pkl", "rb") as file:
        vectorizerMaturity = pickle.load(file)
except FileNotFoundError:
    pass

vectorizerEmotion = None
try:
    with open("emotion_vectorizer.pkl", "rb") as file:
        vectorizerEmotion = pickle.load(file)
except FileNotFoundError:
    pass

def tokenize(doc):
    sentences_list = []
    words_list = []
    sentences_list = sent_tokenize(doc)
    for sentence in sentences_list:
        words = word_tokenize(sentence)
        for word in words:
            words_list.append(word)
    return sentences_list, words_list

nlp = None
def named_entity_recognition(sentence):
    global nlp
    doc = nlp(sentence)
    categories = {}
    for token in doc.ents:
        if token.label_ not in categories:
            categories[token.label_] = []
        if token.text not in categories[token.label_]:
            categories[token.label_].append(token.text)
    for label in categories:
        print(f"{label}: {categories[label]}")
    if categories.get('PERSON'):
        return categories['PERSON']

def predictMaturity(sentences):
    global vectorizerMaturity
    predictions = []
    for sentence in sentences:
        sentence_vector = vectorizerMaturity.transform([sentence])
        prediction = classifierMaturity.predict(sentence_vector)
        predictions.append(prediction[0])
    return predictions

def predictEmotion(sentences):
    global vectorizerEmotion
    predictions = []
    for sentence in sentences:
        sentence_vector = vectorizerEmotion.transform([sentence])
        prediction = classifierEmotion.predict(sentence_vector)
        predictions.append(prediction[0])
    return predictions

def processDocument(doc):
    global nlp
    nlp = spacy.load('en_core_web_sm')
    sentences, words = tokenize(doc)
    characters = set()
    for sentence in sentences:
        character = named_entity_recognition(sentence)
        if character:
            characters.update(character)

    emotionPredictions = predictEmotion(sentences)
    maturityPredictions = predictMaturity(sentences)

    positiveVibes = []
    negativeVibes = []
    for prediction in emotionPredictions:
        if prediction == "joy" or  prediction == "trust":
            positiveVibes.append(prediction)
        else:
            negativeVibes.append(prediction)

    vibe = None
    if len(positiveVibes) > len(negativeVibes):
        vibe = "Positive"
    elif len(positiveVibes) == len(negativeVibes):
        vibe = "Neutral"
    else:
        vibe = "Negative"

    mature_list = []
    teen_list = []
    everyone_list = []
    for prediction in maturityPredictions:
        if prediction == "Mature":
            mature_list.append(prediction)
        elif prediction == "Teen":
            teen_list.append(prediction)
        else:
            everyone_list.append(prediction)

    maturity_len_list = [len(mature_list), len(teen_list), len(everyone_list)]
    maturity_level = max(maturity_len_list)
    if maturity_level == len(mature_list):
        maturity_level = "Mature"
    elif maturity_level == len(teen_list):
        maturity_level = "Teen"
    else:
        maturity_level = "Everyone"
    return characters, len(words), vibe, maturity_level
