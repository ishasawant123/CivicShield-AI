POINTS = {"yes": 2, "sometimes": 1, "no": 0}

TOPIC_LABELS = {
    "mfa": "Multifactor authentication",
    "passwords": "Password habits",
    "phishing": "Phishing and scam awareness",
    "updates": "Software updates",
    "devices": "Device security",
    "network": "Network safety",
    "backup": "Data backup",
    "reporting": "Knowing how to report scams",
}

RESULT_LABELS = {
    "good": "Good",
    "needs_improvement": "Needs Improvement",
    "at_risk": "At Risk",
}


def calculate(questions, answers):
    """
    questions: list of dicts (id, topic, weight, recommendation)
    answers:   dict {question_id: 'yes' | 'sometimes' | 'no'}
    Returns score (0-100), result key, main concern, recommendations.
    """
    total_max = 0
    total_got = 0
    topics = {}  # topic -> [got, max]

    for q in questions:
        w = q["weight"]
        got = w * POINTS[answers[q["id"]]]
        mx = w * 2
        total_got += got
        total_max += mx
        t = topics.setdefault(q["topic"], [0, 0])
        t[0] += got
        t[1] += mx

    score = round(total_got / total_max * 100) if total_max else 0

    if score >= 75:
        result = "good"
    elif score >= 40:
        result = "needs_improvement"
    else:
        result = "at_risk"

    # Main concern = weakest topic (only if something is actually weak)
    main_concern = None
    worst_ratio = 1.0
    for topic, (got, mx) in topics.items():
        ratio = got / mx
        if ratio < worst_ratio:
            worst_ratio = ratio
            main_concern = topic

    # Recommendations: "no" answers first, then "sometimes"; higher weight first
    recs = []
    for q in questions:
        ans = answers[q["id"]]
        if ans != "yes" and q["recommendation"]:
            priority = (0 if ans == "no" else 1, -q["weight"])
            recs.append((priority, q["recommendation"], ans))
    recs.sort(key=lambda r: r[0])

    return {
        "score": score,
        "result": result,
        "result_label": RESULT_LABELS[result],
        "main_concern": TOPIC_LABELS.get(main_concern) if main_concern else None,
        "recommendations": [{"text": r[1], "answer": r[2]} for r in recs],
    }