from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import numpy as np
import time

app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app, resources={r"/*": {"origins": "*"}})


def oracle(param_set):
    try:
        barley = param_set["barley_ratio"]
        water = param_set["water_ratio"]
        temp = param_set["cooking_temp"]
        time_ = param_set["cooking_time"]
        barley_quality = param_set["barley_quality"]
        water_quality = param_set["water_quality"]
        sweetness = param_set.get("sweetness")

        nutrition_score = 100 - abs((barley / water) - 0.5) * 50
        temp_score = 100 - abs(temp - 80)
        time_score = 100 - abs(time_ - 20)
        barley_quality_score = barley_quality
        water_quality_score = water_quality

        return (0.3 * nutrition_score +
                0.2 * temp_score +
                0.2 * time_score +
                0.15 * barley_quality_score +
                0.15 * water_quality_score)
    except Exception:
        return 0

# Quantum Grover's Algorithm (Fast)
def grovers_algorithm(search_space):
    try:
        n = len(search_space)
        if n == 0:
            return {"error": "No data provided."}

        amplitudes = np.ones(n) / np.sqrt(n)
        for _ in range(int(np.sqrt(n))):
            scores = np.array([oracle(p) for p in search_space])
            max_score = np.max(scores)
            score_range = max_score - min(scores) + 1e-6
            scores = (scores - min(scores)) / score_range
            amplitudes = [-amp if scores[i] == 1 else amp for i, amp in enumerate(amplitudes)]
            mean = np.mean(amplitudes)
            amplitudes = [2 * mean - amp for amp in amplitudes]

        best_index = np.argmax(np.abs(amplitudes))
        return search_space[best_index]
    except Exception as e:
        return {"error": f"Quantum algorithm error: {str(e)}"}

# Classical Brute Force (Slower)
def classical_algorithm(search_space):
    try:
        if not search_space:
            return {"error": "No data provided."}
        time.sleep(6)  # Simulated delay
        best = max(search_space, key=oracle)
        return best
    except Exception as e:
        return {"error": f"Classical algorithm error: {str(e)}"}

@app.route("/")
def landing_page():
    return render_template("app.html")

@app.route("/main")
def main_app():
    return render_template("index.html")



# API Route to Get Best Parameters
@app.route("/find_best", methods=["POST"])
def find_best():
    try:
        payload = request.json
        data = payload.get("data", [])
        mode = payload.get("mode", "quantum").lower()

        if not isinstance(data, list) or not all(isinstance(i, dict) for i in data):
            return jsonify({"error": "Invalid input format. Send a JSON list."}), 400

        if mode == "quantum":
            best = grovers_algorithm(data)
        else:
            best = classical_algorithm(data)

        return jsonify(best)
    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
