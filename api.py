#!/usr/bin/env python3
"""
REST API for FedEx price lookup.

Provides a simple HTTP endpoint for querying shipping prices.

Usage:
    python api.py

Endpoints:
    POST /price - Get price for a shipment query
    GET /health - Health check
"""

import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from price_lookup import PriceSearcher, get_price, get_price_details
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize price searcher
API_KEY = os.getenv('OPENROUTER_API_KEY')
MODEL = os.getenv('MODEL', 'google/gemini-2.5-pro')
DEFAULT_DOCUMENT = os.getenv('DOCUMENT_PATH')  # No hardcoded default - user must specify

if not API_KEY:
    print("ERROR: OPENROUTER_API_KEY not found in environment variables")
    print("Please create a .env file with your API key")
    exit(1)

searcher = PriceSearcher(api_key=API_KEY, model=MODEL)


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "model": MODEL,
        "default_document": DEFAULT_DOCUMENT
    })


@app.route('/price', methods=['POST'])
def price_endpoint():
    """
    Get price for a query.

    Request body:
        {
            "query": "Product SKU-123, Quantity 10",
            "document": "data/rates.pdf",  // optional
            "detailed": true  // optional, default false
        }

    Response (detailed=false):
        {
            "price": "$39.85"
        }

    Response (detailed=true):
        {
            "price": "$39.85",
            "details": "FedEx 2Day, Zone 5, 3 lb",
            "reference": "Page 11, U.S. package rates: Zone 5"
        }

    Error response:
        {
            "error": "Error message"
        }
    """
    try:
        # Parse request
        data = request.get_json()

        if not data:
            return jsonify({"error": "Request body must be JSON"}), 400

        query = data.get('query')
        if not query:
            return jsonify({"error": "Missing required field: query"}), 400

        document = data.get('document')
        detailed = data.get('detailed', False)

        # Get price
        if detailed:
            result = get_price_details(query, document)
            return jsonify(result.model_dump()), 200
        else:
            price = get_price(query, document)
            return jsonify({"price": price}), 200

    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500


@app.route('/documents', methods=['GET'])
def list_documents():
    """
    List available documents.

    Response:
        {
            "documents": [
                "data/FedEx_Standard_List_Rates_2025.pdf",
                "data/PriceAnnex.xlsx.pdf"
            ]
        }
    """
    from pathlib import Path

    data_dir = Path('data')
    if not data_dir.exists():
        return jsonify({"documents": []})

    documents = [
        str(f.relative_to('.'))
        for f in data_dir.iterdir()
        if f.is_file() and f.suffix.lower() in ['.pdf', '.md', '.txt']
    ]

    return jsonify({"documents": sorted(documents)})


@app.route('/', methods=['GET'])
def index():
    """API documentation."""
    return jsonify({
        "name": "Price Lookup API",
        "version": "1.0",
        "endpoints": {
            "POST /price": {
                "description": "Get shipping price from query",
                "body": {
                    "query": "Free-form query (required)",
                    "document": "Document path (optional)"
                }
            },
            "GET /health": {
                "description": "Health check"
            },
            "GET /documents": {
                "description": "List available documents"
            }
        },
        "examples": {
            "curl": 'curl -X POST http://localhost:5000/price -H "Content-Type: application/json" -d \'{"query": "Product SKU-123, Quantity 10"}\''
        }
    })


def main():
    """Run the Flask development server."""
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'

    print("=" * 60)
    print("Price Lookup API")
    print("=" * 60)
    print(f"Model: {MODEL}")
    if DEFAULT_DOCUMENT:
        print(f"Default Document: {DEFAULT_DOCUMENT}")
    print(f"Server: http://localhost:{port}")
    print("=" * 60)
    print("\nEndpoints:")
    print(f"  POST http://localhost:{port}/price")
    print(f"  GET  http://localhost:{port}/health")
    print(f"  GET  http://localhost:{port}/documents")
    print("\nExample:")
    print(f'  curl -X POST http://localhost:{port}/price \\')
    print('    -H "Content-Type: application/json" \\')
    print('    -d \'{"query": "Product SKU-123", "document": "pricing.pdf"}\'')
    print("\n" + "=" * 60)

    app.run(host='0.0.0.0', port=port, debug=debug)


if __name__ == '__main__':
    main()
