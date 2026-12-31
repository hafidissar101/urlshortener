from pathlib import Path

def patch(path, old, new):
    f = Path(path)
    text = f.read_text()
    if new in text:
        print(path, "- already done")
    elif old in text:
        f.write_text(text.replace(old, new, 1))
        print(path, "- updated")
    else:
        print(path, "- could not find:", old[:40], "(send me this file)")

patch("app.py",
      "from flask import Flask, abort, redirect, render_template, request",
      "from flask import Flask, abort, redirect, render_template, request\n"
      "from flask_limiter import Limiter\n"
      "from flask_limiter.util import get_remote_address")
patch("app.py",
      "app = Flask(__name__)",
      'app = Flask(__name__)\n'
      '    limiter = Limiter(get_remote_address, app=app, storage_uri="memory://")')
patch("app.py",
      '@app.post("/shorten")',
      '@app.post("/shorten")\n    @limiter.limit("10 per minute")')
patch("app.py",
      '@app.get("/health")',
      '@app.errorhandler(429)\n'
      '    def too_many(_):\n'
      '        return page(429, error="Too many links created. Please wait a minute and try again.")\n\n'
      '    @app.get("/health")')

req = Path("requirements.txt")
if "Flask-Limiter" in req.read_text():
    print("requirements.txt - already done")
else:
    with req.open("a") as f:
        f.write("Flask-Limiter>=3.5,<5\n")
    print("requirements.txt - updated")
