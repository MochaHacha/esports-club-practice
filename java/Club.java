import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.time.format.ResolverStyle;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public final class Club {
    private static final DateTimeFormatter TIME =
        DateTimeFormatter.ofPattern("uuuu-MM-dd'T'HH:mm").withResolverStyle(ResolverStyle.STRICT);

    private Club() { }

    public abstract static class TeamEvent {
        private final String id;
        private final int teamId;
        private final LocalDateTime start;
        private final LocalDateTime end;

        protected TeamEvent(String id, int teamId, String start, String end) {
            this.id = id;
            this.teamId = teamId;
            this.start = LocalDateTime.parse(start, TIME);
            this.end = LocalDateTime.parse(end, TIME);
            if (!this.start.isBefore(this.end)) {
                throw new IllegalArgumentException("The end must be later than the start");
            }
        }

        public abstract String kind();
    }

    public static final class Training extends TeamEvent {
        public Training(String id, int teamId, String start, String end) {
            super(id, teamId, start, end);
        }

        @Override public String kind() { return "TRAINING"; }
    }

    public static final class TournamentMatch extends TeamEvent {
        public TournamentMatch(String id, int teamId, String start, String end) {
            super(id, teamId, start, end);
        }

        @Override public String kind() { return "MATCH"; }
    }

    public interface ConflictPolicy {
        List<String> conflicts(Iterable<TeamEvent> events, TeamEvent candidate);
    }

    public static final class IntervalConflictPolicy implements ConflictPolicy {
        @Override public List<String> conflicts(Iterable<TeamEvent> events, TeamEvent candidate) {
            List<String> collisions = new ArrayList<>();
            for (TeamEvent existing : events) {
                if (existing.teamId == candidate.teamId && !existing.id.equals(candidate.id)
                        && existing.start.isBefore(candidate.end)
                        && candidate.start.isBefore(existing.end)) {
                    collisions.add(existing.id);
                }
            }
            Collections.sort(collisions);
            return collisions;
        }
    }

    public static final class MatchResult {
        private final String eventId;
        private final int teamId;
        private final int scored;
        private final int conceded;

        public MatchResult(String eventId, int teamId, int scored, int conceded) {
            if (scored < 0 || conceded < 0) {
                throw new IllegalArgumentException("Scores must be non-negative integers");
            }
            this.eventId = eventId;
            this.teamId = teamId;
            this.scored = scored;
            this.conceded = conceded;
        }

        public String eventId() { return eventId; }
    }

    public static final class Summary {
        public final long played;
        public final long won;
        public final long drawn;
        public final long lost;
        public final long scored;
        public final long conceded;

        private Summary(long played, long won, long drawn, long lost, long scored, long conceded) {
            this.played = played;
            this.won = won;
            this.drawn = drawn;
            this.lost = lost;
            this.scored = scored;
            this.conceded = conceded;
        }

        @Override public String toString() {
            return played + "," + won + "," + drawn + "," + lost + "," + scored + "," + conceded;
        }
    }

    public static final class SummaryService {
        public Summary summarize(Iterable<MatchResult> results, int teamId) {
            long played = 0, won = 0, drawn = 0, lost = 0, scored = 0, conceded = 0;
            for (MatchResult result : results) {
                if (result.teamId != teamId) {
                    continue;
                }
                played++;
                scored += result.scored;
                conceded += result.conceded;
                if (result.scored > result.conceded) {
                    won++;
                } else if (result.scored == result.conceded) {
                    drawn++;
                } else {
                    lost++;
                }
            }
            return new Summary(played, won, drawn, lost, scored, conceded);
        }
    }
}

