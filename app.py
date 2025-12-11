
# app.py
from flask import Flask, request, jsonify
from runner import run_python_in_docker, CodeTooLongError

app = Flask(__name__)


@app.route("/run", methods=["POST"])
def run_code():
    data = request.get_json(silent=True)

    if not data or "code" not in data:
        return jsonify({
            "success": False,
            "error": "Missing 'code' field in JSON body"
        }), 400

    code = data["code"]

    try:
        result = run_python_in_docker(code)
    except CodeTooLongError as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400
    except Exception as e:
        # Any unexpected error on our side
        return jsonify({
            "success": False,
            "error": f"Internal server error: {e}"
        }), 500

    # If we reached here, we have result from container
    if result["success"]:
        return jsonify({
            "success": True,
            "output": result["output"]
        })
    else:
        return jsonify({
            "success": False,
            "error": result["output"]
        }), 400
@app.route("/")
def home():
    return "Safe Code Executor API is running! Use POST /run"   

if __name__ == "__main__":
    # Run locally on port 5050 (you can change)
    app.run(host="0.0.0.0", port=5050, debug=True)
