PRAGMA foreign_keys = ON;

CREATE TABLE team (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    discipline TEXT NOT NULL
) STRICT;

CREATE TABLE player (
    id INTEGER PRIMARY KEY,
    nickname TEXT NOT NULL UNIQUE
) STRICT;

CREATE TABLE roster (
    team_id INTEGER NOT NULL REFERENCES team(id),
    player_id INTEGER NOT NULL REFERENCES player(id),
    joined_on TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('starter', 'reserve')),
    PRIMARY KEY (team_id, player_id, joined_on)
) STRICT;

CREATE TABLE tournament (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    discipline TEXT NOT NULL
) STRICT;

CREATE TABLE registration (
    team_id INTEGER NOT NULL REFERENCES team(id),
    tournament_id INTEGER NOT NULL REFERENCES tournament(id),
    status TEXT NOT NULL CHECK (status IN ('pending', 'confirmed', 'withdrawn')),
    PRIMARY KEY (team_id, tournament_id)
) STRICT;

CREATE TABLE event (
    id TEXT NOT NULL PRIMARY KEY,
    team_id INTEGER NOT NULL REFERENCES team(id),
    kind TEXT NOT NULL CHECK (kind IN ('TRAINING', 'MATCH')),
    starts_at TEXT NOT NULL,
    ends_at TEXT NOT NULL,
    CHECK (strftime('%Y-%m-%dT%H:%M', starts_at, '+0 seconds') IS starts_at),
    CHECK (strftime('%Y-%m-%dT%H:%M', ends_at, '+0 seconds') IS ends_at),
    CHECK (ends_at > starts_at),
    UNIQUE (id, team_id, kind)
) STRICT;

CREATE TABLE tournament_match (
    event_id TEXT NOT NULL PRIMARY KEY,
    team_id INTEGER NOT NULL,
    kind TEXT NOT NULL DEFAULT 'MATCH' CHECK (kind = 'MATCH'),
    tournament_id INTEGER NOT NULL,
    opponent TEXT NOT NULL CHECK (length(trim(opponent)) > 0),
    FOREIGN KEY (event_id, team_id, kind) REFERENCES event(id, team_id, kind),
    FOREIGN KEY (team_id, tournament_id) REFERENCES registration(team_id, tournament_id)
) STRICT;

CREATE TABLE match_result (
    event_id TEXT NOT NULL PRIMARY KEY REFERENCES tournament_match(event_id),
    scored INTEGER NOT NULL CHECK (scored >= 0),
    conceded INTEGER NOT NULL CHECK (conceded >= 0)
) STRICT;

CREATE INDEX event_team_start ON event(team_id, starts_at);
CREATE INDEX roster_player ON roster(player_id);
CREATE INDEX match_registration ON tournament_match(team_id, tournament_id);

CREATE VIEW results AS
SELECT m.event_id, m.team_id, r.scored, r.conceded
FROM tournament_match AS m
JOIN match_result AS r ON r.event_id = m.event_id;

