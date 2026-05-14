import json
import random
from pathlib import Path
from flask import Flask, render_template, jsonify, request, session

app = Flask(__name__)
app.secret_key = "aws-ccp-study-local"

DATA = Path(__file__).parent / "data"

def load_cards():
    with open(DATA / "flashcards.json", encoding="utf-8") as f:
        return json.load(f)

def load_quiz():
    with open(DATA / "preguntas.json", encoding="utf-8") as f:
        return json.load(f)


@app.route("/")
def index():
    cards = load_cards()
    quiz  = load_quiz()
    stats = {
        "total_cards": len(cards),
        "total_quiz":  len(quiz),
        "domains": {
            "D1": sum(1 for c in cards if c["d"] == "D1"),
            "D2": sum(1 for c in cards if c["d"] == "D2"),
            "D3": sum(1 for c in cards if c["d"] == "D3"),
            "D4": sum(1 for c in cards if c["d"] == "D4"),
        }
    }
    return render_template("index.html", stats=stats)


@app.route("/flashcards")
def flashcards():
    domain = request.args.get("d", "all")
    cards  = load_cards()
    if domain != "all":
        cards = [c for c in cards if c["d"] == domain]
    random.shuffle(cards)
    return render_template("flashcards.html", cards=cards, domain=domain, total=len(cards))


@app.route("/simulacro")
def simulacro():
    domain = request.args.get("d", "all")
    n      = int(request.args.get("n", 65))
    quiz   = load_quiz()
    if domain != "all":
        quiz = [q for q in quiz if q["d"] == domain]
    random.shuffle(quiz)
    selected = quiz[:n]
    # Shuffle options for each question keeping track of correct answer
    for q in selected:
        correct_text = q["opts"][q["c"]]
        opts_shuffled = q["opts"][:]
        random.shuffle(opts_shuffled)
        q["opts_display"] = opts_shuffled
        q["correct_text"] = correct_text
    return render_template("simulacro.html", quiz=selected, domain=domain, total=len(selected))


@app.route("/repaso")
def repaso():
    return render_template("repaso.html")


@app.route("/api/cards")
def api_cards():
    domain = request.args.get("d", "all")
    cards  = load_cards()
    if domain != "all":
        cards = [c for c in cards if c["d"] == domain]
    return jsonify(cards)


@app.route("/api/quiz")
def api_quiz():
    domain = request.args.get("d", "all")
    n      = int(request.args.get("n", 65))
    quiz   = load_quiz()
    if domain != "all":
        quiz = [q for q in quiz if q["d"] == domain]
    random.shuffle(quiz)
    return jsonify(quiz[:n])


if __name__ == "__main__":
    print("\n  AWS CCP Study App — Flask")
    print("  Abre: http://localhost:5000\n")
    app.run(debug=True, port=5000)
