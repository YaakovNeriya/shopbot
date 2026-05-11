import uuid
from flask import Flask, request, jsonify, Response, render_template
from services.automation_service import start_automation_background, log_queues, results_store

app = Flask(__name__, template_folder='../templates')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/search', methods=['POST'])
def search_endpoint():
    data = request.json or {}
    query = data.get('query', '').strip()
    headless = data.get('headless', True)
    max_price = data.get('max_price', None)

    # Input validation
    if not query:
        return jsonify({"status": "error", "message": "Search query cannot be empty."}), 400

    if max_price is not None:
        try:
            max_price = float(max_price)
            if max_price <= 0:
                return jsonify({"status": "error", "message": "Max price must be a positive number."}), 400
        except (ValueError, TypeError):
            return jsonify({"status": "error", "message": "Max price must be a valid number."}), 400

    request_id = str(uuid.uuid4())
    start_automation_background(request_id, query, headless, max_price)

    return jsonify({
        "status": "success",
        "message": "Automation started in background.",
        "request_id": request_id
    })

@app.route('/api/status/<request_id>', methods=['GET'])
def status_endpoint(request_id):
    def generate():
        q = log_queues.get(request_id)
        if not q:
            yield "data: Invalid request ID or execution not found.\n\n"
            return
        while True:
            msg = q.get()
            if msg == "DONE":
                yield "data: DONE\n\n"
                break
            yield f"data: {msg}\n\n"
    return Response(generate(), mimetype='text/event-stream')

@app.route('/api/results/<request_id>', methods=['GET'])
def results_endpoint(request_id):
    """
    Returns the list of normalized products collected by the automation for the UI.
    """
    products = results_store.get(request_id, [])
    return jsonify({"products": products})

if __name__ == '__main__':
    app.run(debug=True, port=5000)