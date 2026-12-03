from flask import Flask, request, jsonify, abort, url_for
from flask_cors import CORS
from stockAnalyze import getCompanyStockInfo
from analyze import analyzeText
import json

f = open("test/result.json")
stockDataTest = json.load(f)

app = Flask(__name__, static_folder="result", static_url_path="/result")
CORS(app)


@app.route("/health", methods=["GET"])
def healthCheck():
    return "Flask server is up and running"


@app.route("/analyze-stock/<ticker>", methods=["GET"])
def analyzeStock(ticker):
    mockResponse = stockDataTest.copy()
    mockResponse["wordCloudUrl"] = url_for(
        "static", filename="wordcloud.png", _external=True
    )
    return mockResponse

    # if len(ticker) > 5 or not ticker.isidentifier():
    #     abort(400, "Invalid ticker symbol")
    # try:
    analysis = getCompanyStockInfo(ticker)
    # except NameError as e:
    #     abort(404, e)
    # except:
    #     abort(500, "Something went wrong running the stock analysis")
    return analysis


@app.route("/analyze-text", methods=["POST"])
def analyzeTextHandler():
    data = request.get_json()
    if "text" not in data or not data["text"]:
        abort(400, "No text provided to analyse")
    analysis = analyzeText(data["text"])
    return analysis


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
