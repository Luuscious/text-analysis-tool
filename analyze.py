import re, nltk, json
import matplotlib.pyplot as plt

nltk.download("punkt_tab")
nltk.download("wordnet")
nltk.download("omw-1.4")
nltk.download("averaged_perceptron_tagger_eng")
nltk.download("stopwords")
nltk.download("averaged_perceptron_tagger")
nltk.download("vader_lexicon")
from wordcloud import WordCloud
from nltk.corpus import wordnet
from nltk.corpus import stopwords
from random_username.generate import generate_username
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.stem import WordNetLemmatizer
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from pathlib import Path

wordLemmatizer = WordNetLemmatizer()
stopList = stopwords.words("english")
sentimentAnalyzer = SentimentIntensityAnalyzer()


# Welcome User
def welcomeUser():
    print(
        "\nWelcome to the Text-analysis Tool, I will help mine and analyse a body of text from a file you give to me"
    )


# Get Username
def getUsername():

    maxAttempts = 3
    attempts = 0

    while attempts < maxAttempts:
        # Print message prompting user to input their name
        inputPrompt = ""
        if attempts == 0:
            inputPrompt = "\nTo begin, Please enter your username:\n"
        else:
            inputPrompt = "\nPlease try again:\n"
        usernameFromInput = input(inputPrompt)

        # Validate username
        if len(usernameFromInput) < 5 or not usernameFromInput.isidentifier():
            print(
                "Your username must be at least 5 characters long, alphanumeric only, have no spaces, and cannot start with a number"
            )
        else:
            return usernameFromInput

        attempts += 1

    print(
        "\nExhausted all "
        + str(maxAttempts)
        + " attempts, Assigning new username instead..."
    )
    return generate_username()[0]


# Greet the User
def greetUser(name):
    print("Hello, " + name)


# Get text from file
def getArticleText():
    f = open("files/article.txt", "r")
    rawText = f.read()
    f.close()
    return rawText.replace("\n", " ").replace("\r", "")


# Extract sentences from raw text body
def tokenizeSentences(rawText):
    return sent_tokenize(rawText)


# Extract words from list of sentences
def tokenizeWords(sentences):
    words = []
    for sentence in sentences:
        words.extend(word_tokenize(sentence))
    return words


def extractKeySentences(sentences, searchPattern):
    matchedSentences = []

    for sentence in sentences:
        # If sentence matches desired pattern, add it to matchedSentences
        if re.search(searchPattern, sentence.lower()):
            matchedSentences.append(sentence)
    return matchedSentences


# Get the average words per sentence, excluding punctuation
def getWordsPerSentence(sentences):
    totalWords = 0
    for sentence in sentences:
        totalWords += len(sentence.split(" "))
    return totalWords / len(sentences)


# Convert part of speech from pos_tag() function into wordnet compatible pos tag
posToWordnetTag = {
    "J": wordnet.ADJ,
    "V": wordnet.VERB,
    "N": wordnet.NOUN,
    "R": wordnet.ADV,
}


def treebankPosToWordnetPos(partOfSpeech):
    posFirstChar = partOfSpeech[0]
    if posFirstChar in posToWordnetTag:
        return posToWordnetTag[posFirstChar]
    return wordnet.NOUN


# convert raw tokenized list of (word, POS) tuple to a list of strings that only include valid english words
def cleanseWordList(posTaggedWordTuples):
    cleansedWords = []
    invalidWordPattern = "[^a-zA-Z-+]"
    for posTaggedWordTuple in posTaggedWordTuples:
        word = posTaggedWordTuple[0]
        pos = posTaggedWordTuple[1]
        cleansedWord = word.replace(".", "").lower()
        if (not re.search(invalidWordPattern, cleansedWord)) and len(cleansedWord) > 1:
            cleansedWords.append(
                wordLemmatizer.lemmatize(cleansedWord, treebankPosToWordnetPos(pos))
            )
    return cleansedWords


def analyzeText(textToAnalyze):
    articleSentences = tokenizeSentences(textToAnalyze)
    articleWords = tokenizeWords(articleSentences)

    # Get Analytics
    stockSearchPattern = "[0-9]|[%$€£]|thousand|million|billion|trillion|profit|loss"
    keySentences = extractKeySentences(articleSentences, stockSearchPattern)
    wordsPerSentence = getWordsPerSentence(articleSentences)

    # Get Word Analytics
    wordsPosTagged = nltk.pos_tag(articleWords)
    articleWordsCleansed = cleanseWordList(wordsPosTagged)

    # Generate the word cloud
    separator = " "
    resultDirectory = Path(__file__).resolve().parent / "result"
    resultDirectory.mkdir(parents=True, exist_ok=True)

    wordCloudFilePath = resultDirectory / "wordcloud.png"
    wordcloud = WordCloud(
        background_color="white",
        colormap="tab10",
        max_words=100,
        max_font_size=50,
        scale=3,
        collocations=False,
    ).generate(separator.join(articleWordsCleansed))

    wordcloud.to_file(wordCloudFilePath)

    # Run sentiment analysis
    sentimentResult = sentimentAnalyzer.polarity_scores(textToAnalyze)

    # Collate analysis into one dictionary
    finalResult = {
        "data": {
            "keySentences": keySentences,
            "wordsPerSentence": round(wordsPerSentence, 1),
            "sentiment": sentimentResult,
            "wordCloudFilePath": "result/wordcloud.png",
        },
        "metadata": {
            "sentencesAnalyzed": len(articleSentences),
            "wordAnalyzed": len(articleWordsCleansed),
        },
    }
    return finalResult


def runAsFile():
    # Get User Details
    welcomeUser()
    username = getUsername()
    greetUser(username)
    articleTextRaw = getArticleText()
    analyzeText(articleTextRaw)
