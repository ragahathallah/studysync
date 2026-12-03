"""StudySync - entry point. Jalankan: python app.py"""
import os
from flask import Flask, g, session, render_template
import config
from database import get_db, close_db, init_db
from helpers import register_filters

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config["DATABASE"] = os.path.join(app.instance_path, "studysync.db")
    app.teardown_appcontext(close_db)
    register_filters(app)

    from routes import auth, dashboard, courses, partners, groups, schedule, locations, profile
    for m in (auth, dashboard, courses, partners, groups, schedule, locations, profile):
        app.register_blueprint(m.bp)

    @app.before_request
    def load_user():
        uid = session.get("user_id")
        g.user = None
        if uid:
            g.user = get_db().execute("""SELECT u.*, p.program, p.angkatan FROM users u
                JOIN student_profiles p ON p.user_id=u.id WHERE u.id=?""", (uid,)).fetchone()
            if g.user is None:
                session.clear()

    @app.context_processor
    def inject():
        unread = 0
        if g.get("user"):
            unread = get_db().execute("SELECT COUNT(*) FROM notifications WHERE user_id=? AND is_read=0",
                                      (g.user["id"],)).fetchone()[0]
        return dict(DAYS=config.DAYS, PROGRAMS=config.PROGRAMS, STYLES=config.STUDY_STYLES,
                    GOALS=config.STUDY_GOALS, unread=unread)

    @app.errorhandler(403)
    @app.errorhandler(404)
    def err(e):
        return render_template("error.html", e=e), e.code

    init_db(app)
    return app

app = create_app()
if __name__ == "__main__":
    app.run(debug=True)
