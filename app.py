import os
import uuid  # ファイル名の一意性を保つために使用

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

import sqlite3
from werkzeug.utils import secure_filename

app = Flask(__name__)

# ファイルのアップロード先フォルダを指定
UPLOAD_FOLDER = 'static/images'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# アップロードを許可する拡張子
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
# ファイルサイズの制限を設定 (5MB)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

# データベースファイルのパス
DB_PATH = 'database.db'

# アップロードされたファイルが許可された拡張子かチェック
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# アプリ起動時にデータベースとテーブルを初期化する
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS exercises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            image_filename TEXT
        )
    ''')
    conn.commit()
    conn.close()

# アプリケーション起動時に実行
init_db()

# ウェブサイトのトップページ
@app.route('/')
def home():
    return render_template('index.html')

# ★ここから新しいルートを追加★
@app.route('/api/exercises')
def get_exercises():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT title, description, image_filename FROM exercises')
    exercises = cursor.fetchall()
    conn.close()

    # 取得したデータをJSON形式に変換
    exercise_list = [
        {"title": row[0], "description": row[1], "image_filename": row[2]}
        for row in exercises
    ]
    return jsonify(exercise_list)

# エクササイズ登録ページの表示とデータ保存
@app.route('/add_exercise', methods=['GET', 'POST'])
def add_exercise():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        image_file = request.files.get('image_file')
        filename = None

        # 画像ファイルがある場合の処理
        if image_file and image_file.filename != '' and allowed_file(image_file.filename):
            # ファイル名を安全にしてから一意のIDを付ける
            ext = os.path.splitext(image_file.filename)[1]
            filename = f"{uuid.uuid4().hex}{ext}"
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image_file.save(save_path)
        elif image_file and image_file.filename != '':
            flash('許可されていないファイル形式です。', 'danger')
            return redirect(url_for('add_exercise'))

        # データベースに保存
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO exercises (title, description, image_filename) VALUES (?, ?, ?)',
            (title, description, filename)
        )
        conn.commit()
        conn.close()

        flash('エクササイズを登録しました！', 'success')
        return redirect(url_for('home'))

    return render_template('add_exercise.html')

if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.run(debug=True)