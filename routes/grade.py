from flask import Blueprint, render_template, request, redirect, url_for
from models import Grade, User, Subject

# Blueprintの作成
grade_bp = Blueprint('grade', __name__, url_prefix='/grades')

DUPLICATE_ERROR = 'このユーザーの、この科目の成績はすでに登録されています。'

def find_same_grade(user_id, subject_id):
    # 同じユーザー・同じ教科の成績を探す（なければ None）
    return Grade.get_or_none((Grade.user == user_id) & (Grade.subject == subject_id))


@grade_bp.route('/')
def list():
    grades = Grade.select()
    return render_template('grade_list.html', title='成績一覧', items=grades)


@grade_bp.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        user_id = request.form['user_id']
        subject_id = request.form['subject_id']
        rate = request.form['rate']
        if find_same_grade(user_id, subject_id):
            return render_template('grade_add.html', users=User.select(),subjects=Subject.select(), error=DUPLICATE_ERROR)
        Grade.create(user=user_id, subject=subject_id, rate=rate)
        return redirect(url_for('grade.list'))
    
    users = User.select()
    subjects = Subject.select()
    return render_template('grade_add.html', users=users, subjects=subjects)


@grade_bp.route('/edit/<int:grade_id>', methods=['GET', 'POST'])
def edit(grade_id):
    grade = Grade.get_or_none(Grade.id == grade_id)
    if not grade:
        return redirect(url_for('grade.list'))

    if request.method == 'POST':
        user_id = request.form['user_id']
        subject_id = request.form['subject_id']
        same = find_same_grade(user_id, subject_id)
        if same and same.id != grade.id:
            return render_template('grade_edit.html', grade=grade, users=User.select(),subjects=Subject.select(), error=DUPLICATE_ERROR)
        grade.user = user_id
        grade.subject = subject_id
        grade.rate = request.form['rate']
        grade.save()
        return redirect(url_for('grade.list'))

    users = User.select()
    subjects = Subject.select()
    return render_template('grade_edit.html', grade=grade, users=users, subjects=subjects)
