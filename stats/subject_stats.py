from models import Subject


def get_subject_stats():
    stats = []
    for subject in Subject.select():
        counts = {'秀': 0, '優': 0, '良': 0, '可': 0, '不可': 0}
        for grade in subject.grades:
            counts[grade.rate] += 1

        total = sum(counts.values())
        if total == 0:
            continue

        stats.append({'name': subject.name, 'total': total, 'counts': counts})
    # 不可の割合が少ない順。同じなら、可の割合が少ない順
    stats.sort(key=lambda s: (s['counts']['不可'] / s['total'],s['counts']['可'] / s['total']))
    return stats