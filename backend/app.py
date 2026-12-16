"""
Flask Application Factory for the Data-Driven Buzz Wire Challenge System.
Runs on Windows 11 laptop, connecting SQLite, AudioService, ArduinoSerialService, and Dashboard UI.
"""

from __future__ import annotations

import os
from dotenv import load_dotenv
from flask import Flask

from backend.database.db import DatabaseManager
from backend.routes.api import api_bp
from backend.routes.pages import pages_bp
from backend.services.analytics_service import AnalyticsService
from backend.services.audio_service import AudioService
from backend.services.game_engine import GameEngine
from backend.services.serial_service import ArduinoSerialService

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def create_app(db_path: str | None = None, init_audio: bool = True) -> Flask:
    load_dotenv(os.path.join(ROOT_DIR, ".env"))

    app = Flask(
        __name__,
        template_folder=os.path.join(ROOT_DIR, "frontend", "templates"),
        static_folder=os.path.join(ROOT_DIR, "frontend", "static"),
    )

    db = DatabaseManager(db_path=db_path)
    vol = float(db.get_setting("audio_volume", "0.80") or "0.80")
    muted = (db.get_setting("audio_muted", "0") == "1")
    audio = AudioService(volume=vol, muted=muted) if init_audio else AudioService(audio_dir="__disabled__", volume=vol, muted=True)
    engine = GameEngine(db=db, audio=audio)
    analytics = AnalyticsService(db=db)
    baud = int(db.get_setting("serial_baud", "115200") or "115200")
    serial_svc = ArduinoSerialService(on_event=engine.handle_serial_event, baud_rate=baud)

    app.extensions["buzz_services"] = {
        "db": db,
        "audio": audio,
        "engine": engine,
        "analytics": analytics,
        "serial": serial_svc,
    }

    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp)
    return app


if __name__ == "__main__":
    application = create_app()
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_PORT", "5000"))
    print(f"Smart Buzz Wire Dashboard starting at http://{host}:{port}")
    application.run(host=host, port=port, debug=False, use_reloader=False)
