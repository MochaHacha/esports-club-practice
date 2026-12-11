BEGIN;
INSERT INTO team VALUES (1,'Vector','Учебная дисциплина'), (2,'Orbit','Учебная дисциплина');
INSERT INTO player VALUES (1,'Nova'), (2,'Pulse'), (3,'Pixel');
INSERT INTO roster VALUES (1,1,'2026-11-01','starter'), (1,2,'2026-11-01','reserve'), (2,3,'2026-11-01','starter');
INSERT INTO tournament VALUES (1,'Осенний кубок','Учебная дисциплина');
INSERT INTO registration VALUES (1,1,'confirmed'), (2,1,'confirmed');
INSERT INTO event VALUES
    ('T1',1,'TRAINING','2026-11-25T18:00','2026-11-25T19:00'),
    ('M1',1,'MATCH','2026-11-25T20:00','2026-11-25T21:00'),
    ('T2',2,'TRAINING','2026-11-25T18:00','2026-11-25T19:00'),
    ('M2',1,'MATCH','2026-11-26T20:00','2026-11-26T21:00'),
    ('M3',1,'MATCH','2026-11-27T20:00','2026-11-27T21:00'),
    ('M4',2,'MATCH','2026-11-27T20:00','2026-11-27T21:00');
INSERT INTO tournament_match (event_id,team_id,tournament_id,opponent)
VALUES ('M1',1,1,'North'), ('M2',1,1,'South'), ('M3',1,1,'West'), ('M4',2,1,'East');
INSERT INTO match_result VALUES ('M1',2,0), ('M2',1,1), ('M3',0,2), ('M4',3,0);
COMMIT;

