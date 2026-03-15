def classify_move(eval_before, eval_after):
    drop = eval_before - eval_after

    if drop <= 20:
        return "Excellent move"
    elif drop <= 80:
        return "Good move"
    elif drop <= 200:
        return "Inaccuracy"
    elif drop <= 500:
        return "Mistake"
    else:
        return "Blunder"


def detect_missed_opportunity(eval_best, eval_played, threshold=80):
    return (eval_best - eval_played) >= threshold
