#!/bin/bash
# setup.sh — Run this once to set up the backend

set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  SocialApp — Backend Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

cd "$(dirname "$0")/backend"

# 1. Create virtual environment
echo ""
echo "→ Creating Python virtual environment..."
python3 -m venv venv

# 2. Activate it
source venv/bin/activate

# 3. Install dependencies
echo "→ Installing packages (Django, DRF, corsheaders)..."
pip install -r requirements.txt --quiet

# 4. Run migrations (creates db.sqlite3)
echo "→ Setting up database..."
python manage.py makemigrations users
python manage.py makemigrations posts
python manage.py migrate

# 5. Create superuser (admin panel)
echo ""
echo "→ Create an admin account (for /admin panel):"
python manage.py createsuperuser --username admin || true

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  ✅  Setup complete!"
echo ""
echo "  To START the backend server, run:"
echo "    cd backend && source venv/bin/activate && python manage.py runserver"
echo ""
echo "  Then open frontend/index.html in your browser."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
