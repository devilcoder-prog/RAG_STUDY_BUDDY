# src/spaced_repetition.py
from datetime import date, timedelta


def sm2(quality: int, repetitions: int, ease_factor: float, interval: int):
    """
    Implements the SM-2 spaced repetition algorithm.

    quality: 0-5 rating of how well the card was recalled
        0-2 = incorrect/forgotten, 3-5 = correct (5 = easiest)
    repetitions: how many consecutive correct reviews so far
    ease_factor: current ease factor for this card (starts at 2.5)
    interval: current interval in days

    Returns updated (repetitions, ease_factor, interval, next_review_date)
    """
    if quality < 3:
        # forgot the card - reset progress, review again tomorrow
        repetitions = 0
        interval = 1
    else:
        if repetitions == 0:
            interval = 1
        elif repetitions == 1:
            interval = 6
        else:
            interval = round(interval * ease_factor)
        repetitions += 1

    # update ease factor - this formula is SM-2's standard formula,
    # it nudges ease_factor up for easy cards, down for hard ones,
    # but never lets it drop below 1.3 (a floor so cards don't spiral
    # into being reviewed too frequently forever)
    ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    ease_factor = max(1.3, ease_factor)

    next_review_date = date.today() + timedelta(days=interval)

    return {
        "repetitions": repetitions,
        "ease_factor": round(ease_factor, 2),
        "interval": interval,
        "next_review_date": next_review_date.isoformat(),
    }