"""
Wandercraft Quote Generator – Flask web app
Run: python app.py  →  open http://localhost:5050
"""
from flask import Flask, render_template, request, send_file, jsonify
import io, json
from datetime import datetime
from pdf_generator import generate_quote

app = Flask(__name__)

REPS = [
    {"name": "Sophie Pellas",      "title": "VP Business Development", "email": "sophie.pellas@wandercraft.health",    "phone": "718-864-6376"},
    {"name": "Chloe Jelenc",       "title": "Territory Manager",        "email": "chloe.jelenc@wandercraft.health",     "phone": "616-375-2745"},
    {"name": "Jeff Despommier",    "title": "Territory Manager",        "email": "jeffrey.despommier@wandercraft.health","phone": ""},
]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/reps")
def get_reps():
    return jsonify(REPS)

@app.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json()
        pdf_bytes = generate_quote(data)
        partner   = data.get("partner", {}).get("name", "Quote").replace(" ", "_")
        date_str  = datetime.now().strftime("%Y%m%d")
        filename  = f"Quote_{partner}_{date_str}.pdf"
        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=filename,
        )
    except Exception as e:
        import traceback
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5050))
    print(f"\n🚀  Wandercraft Quote Generator")
    print(f"   Open your browser at:  http://localhost:{port}\n")
    app.run(debug=False, host="0.0.0.0", port=port)
