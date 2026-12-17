from flask import Flask, render_template
from models import initialize_database
from routes import blueprints
from stats.subject_stats import get_subject_stats
from stats.gpa_stats import get_gpa_stats

app = Flask(__name__)

# データベースの初期化
initialize_database()

# 各Blueprintをアプリケーションに登録
for blueprint in blueprints:
    app.register_blueprint(blueprint)

# ホームページのルート
@app.route('/')
def index():
    return render_template(
    'index.html',
    subject_stats=get_subject_stats(),
    gpa_stats=get_gpa_stats(),
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
