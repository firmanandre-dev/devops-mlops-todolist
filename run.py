"""
run.py - Entry point aplikasi Flask.
Jalankan: python run.py
Atau gunakan Docker: docker-compose up
"""

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
