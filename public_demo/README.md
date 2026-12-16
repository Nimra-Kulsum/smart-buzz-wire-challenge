# Smart Buzz Wire Challenge — Public Demo Version

This folder (`public_demo/`) is a **standalone, read-only public demonstration** of the Smart Buzz Wire Challenge dashboard.

- **Completely Separate from Local Hardware App:** Does not touch your local SQLite database (`backend/database/buzz_wire.db`), laptop files, or Arduino COM ports.
- **Works 24/7 Without Your Laptop or Arduino:** Uses deterministic `SAMPLE / DEMO` players and simulated game sessions plus a browser-based interactive simulator.
- **Status:** Prepared and verified locally — **not yet deployed online** until you follow one of the free hosting guides below.

---

## Recommended Simplest Free Hosting Options

### Option 1: Render.com (Recommended — Automatic GitHub Deploy)
Render's **Free Web Service** deploys directly from GitHub with `HTTPS` included (note: free services spin down after ~15 minutes of inactivity and wake in ~30 seconds when someone opens your link).

1. Push this project to a GitHub repository (including the `public_demo/` folder).
2. Sign in to **render.com** (free account, using GitHub).
3. Click **New + → Web Service** and select your repository.
4. Set:
   - **Root Directory:** `public_demo`
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2`
   - **Instance Type:** `Free`
5. Click **Create Web Service**. Once the build finishes, Render gives you a shareable public URL like `https://smart-buzz-wire-demo.onrender.com`.

### Option 2: PythonAnywhere (Free Beginner Tier — No Spin-Down Sleep)
PythonAnywhere hosts Flask apps directly with an always-responsive URL (`https://yourusername.pythonanywhere.com`).

1. Create a free Beginner account at **pythonanywhere.com**.
2. Open a Bash console on PythonAnywhere and upload/clone the `public_demo/` folder into `/home/yourusername/public_demo`.
3. Install Flask inside a virtualenv:
   ```bash
   mkvirtualenv --python=/usr/bin/python3.12 demo-env
   pip install -r ~/public_demo/requirements.txt
   ```
4. Go to the **Web** tab → **Add a new web app** → **Manual configuration** → **Python 3.12**.
5. Set **Source code** to `/home/yourusername/public_demo` and **Virtualenv** to `/home/yourusername/.virtualenvs/demo-env`.
6. Edit the **WSGI configuration file** to import from `wsgi.py`:
   ```python
   import sys
   sys.path.insert(0, '/home/yourusername/public_demo')
   from wsgi import application
   ```
7. Click **Reload** and share `https://yourusername.pythonanywhere.com`.

---

## Test the Public Demo Locally Before Deploying

```powershell
cd C:\Users\0011TU\.gemini\antigravity\scratch\smart-buzz-wire-challenge\public_demo
..\.venv\Scripts\python.exe app.py
```
Then open `http://127.0.0.1:5050` in your browser.
