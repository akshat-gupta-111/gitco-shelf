"""Read-only library API for the Open Shelf mobile app."""
from flask import Flask, jsonify

app = Flask(__name__)
BOOKS = {1: "Little Women", 2: "Treasure Island"}


@app.get("/books/<int:book_id>")
def book(book_id):
    if book_id in BOOKS:
        return jsonify(title=BOOKS[book_id])
    return jsonify(error="Book not found", book_id=book_id), 200
