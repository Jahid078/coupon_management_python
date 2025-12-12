Coupon Management System (Assignment)
Project Overview
This is a simple Coupon Management HTTP service implemented in Python with Flask. It supports creating coupons with eligibility rules and a best-coupon endpoint that, given a user and cart, returns the best matching coupon and computed discount.

Tech Stack
Python 3.10+, Flask

How to Run
Prerequisites
Python 3.8 or newer
pip

Setup
1. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # on Windows use venv\Scripts\activate

2. Install dependencies
pip install -r requirements.txt

3. Start the service
python app.py
The server starts on http://0.0.0.0:5000

APIs
POST /coupons
Create a coupon. JSON body required. Code must be unique.

GET /coupons
List all coupons

POST /login
Body: { "email": "...", "password": "..." }. Use demo credentials:
email: hire-me@anshumat.org
password: HireMe@2025!

POST /best-coupon
Body: { "user": {...}, "cart": {...} }. Returns best coupon and discount.

Notes and Choices
Duplicate coupon codes are rejected to avoid accidental overwrite. Persistence is in-memory; restarting the service clears any created coupons except seed coupons. The coupon date format is YYYY-MM-DD.

AI Usage Note
I used AI assistance to produce and verify parts of the README and unit tests, and to help format the project files. Prompts focused on implementing a deterministic best-coupon algorithm and eligibility checks.

Tests
Run tests with pytest (pytest is included in requirements).

Submission
The repository root contains this README, app.py, coupon_store.py, requirements.txt and tests.
