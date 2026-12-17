from models import User

GRADE_POINTS = {
    '秀': 4,
    '優': 3,
    '良': 2,
    '可': 1,
    '不可': 0,
}


def calculate_point(nickname, grade_rows):
    total_credits = sum(credits for rate, credits in grade_rows)
    earned_credits = sum(
        credits for rate, credits in grade_rows if rate != '不可'
    )
    weighted_points = sum(
        GRADE_POINTS.get(rate, 0) * credits
        for rate, credits in grade_rows
    )
    gpa = round(weighted_points / total_credits, 2) if total_credits else 0
    return {'x': gpa, 'y': earned_credits, 'label': nickname}


def get_gpa_stats():
    points = []
    for user in User.select():
        grade_rows = [
            (grade.rate, grade.subject.credits)
            for grade in user.grades
        ]
        if grade_rows:
            points.append(calculate_point(user.nickname, grade_rows))
    return points