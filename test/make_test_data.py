"""テストデータを作るスクリプト

使い方：アプリを止めてから、app.py があるフォルダで実行する
    python test/make_test_data.py

今のデータは my_database_backup_日時.db に残してから、新しく作り直す。
データはすべて架空のもの。
"""
import os
import random
import sys
from datetime import datetime

# test フォルダの1つ上（app.py がある場所）で動かす
APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(APP_DIR)
sys.path.insert(0, APP_DIR)

# 今のデータをバックアップする
if os.path.exists('my_database.db'):
    backup = datetime.now().strftime('my_database_backup_%Y%m%d_%H%M%S.db')
    os.rename('my_database.db', backup)
    print(f'今のデータを {backup} に残しました')

from models import Grade, Subject, User, initialize_database  # noqa: E402
from models.db import db  # noqa: E402

random.seed(11)  # 毎回同じデータになるようにする
RATES = ['不可', '可', '良', '優', '秀']

NAMES = [
    'ねこ', 'いぬ', 'うさぎ', 'ぱんだ', 'きつね', 'たぬき', 'ぺんぎん', 'こあら', 'らっこ', 'いるか',
    'くじら', 'ふくろう', 'すずめ', 'つばめ', 'かもめ', 'りす', 'はりねずみ', 'あるぱか', 'ひつじ', 'やぎ',
    'しろくま', 'かわうそ', 'もぐら', 'かめ', 'かえる', 'きりん', 'ぞう', 'らいおん', 'とら', 'しまうま',
]

# (教科名, 単位数, 受けた人数, 難しさ)  難しさが大きいほど評価が下がる
NORMAL_SUBJECTS = [
    ('プログラミング', 3, 28, 0.2),
    ('データベース', 2, 24, 0.6),
    ('物理学', 2, 18, 1.5),
    ('英語', 1, 30, 0.0),
    ('体育', 1, 26, -1.2),
    ('情報倫理', 2, 22, -0.7),
    ('統計学', 2, 16, 1.0),
]

initialize_database()
with db.atomic():
    users = [User.create(nickname=n, school_year=i % 4 + 1) for i, n in enumerate(NAMES)]
    ability = {u.id: random.gauss(2.5, 0.8) for u in users}

    # 平均点はどちらも2.0だが、分布がまったく違う2教科
    split = Subject.create(name='微分積分', credits=2)
    members = sorted(random.sample(users, 20), key=lambda u: ability[u.id])
    for i, u in enumerate(members):
        Grade.create(user=u, subject=split, rate='不可' if i < 10 else '秀')

    flat = Subject.create(name='心理学', credits=2)
    for u in random.sample(users, 20):
        Grade.create(user=u, subject=flat, rate='良')

    for name, credits, count, hard in NORMAL_SUBJECTS:
        subject = Subject.create(name=name, credits=credits)
        for u in random.sample(users, count):
            point = round(ability[u.id] - hard + random.gauss(0, 0.7))
            Grade.create(user=u, subject=subject, rate=RATES[max(0, min(4, point))])

    # 1人しか受けていない教科（人数を見ないと誤解する例）
    alone = Subject.create(name='天文学', credits=1)
    Grade.create(user=users[0], subject=alone, rate='優')

print(f'ユーザー{User.select().count()}人、教科{Subject.select().count()}個、成績{Grade.select().count()}件を作りました')
