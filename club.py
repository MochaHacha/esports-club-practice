"""Procedural algorithms for the esports club prototype."""
from datetime import datetime
import re


def event(event_id, team_id, start, end):
    time_pattern = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}"
    if not all(re.fullmatch(time_pattern, value) for value in (start, end)):
        raise ValueError("Use YYYY-MM-DDTHH:MM")
    start_time, end_time = (datetime.strptime(value, "%Y-%m-%dT%H:%M")
                            for value in (start, end))
    if end_time <= start_time:
        raise ValueError("The end must be later than the start")
    return event_id, team_id, start_time, end_time


def conflicts(events, candidate):
    candidate_id, team, start, end = candidate
    collisions = []
    for existing_id, owner, booked_start, booked_end in events:
        if owner == team and existing_id != candidate_id:
            if booked_start < end and start < booked_end:
                collisions.append(existing_id)
    return sorted(collisions)


def result(event_id, team_id, scored, conceded):
    if any(type(score) is not int or score < 0 for score in (scored, conceded)):
        raise ValueError("Scores must be non-negative integers")
    return event_id, team_id, scored, conceded


def summary(results, team):
    played = won = drawn = lost = scored = conceded = 0
    for _, owner, points_for, points_against in results:
        if owner != team:
            continue
        played += 1
        scored += points_for
        conceded += points_against
        if points_for > points_against:
            won += 1
        elif points_for == points_against:
            drawn += 1
        else:
            lost += 1
    return played, won, drawn, lost, scored, conceded

