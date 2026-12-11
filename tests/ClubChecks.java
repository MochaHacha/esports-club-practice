import java.util.Arrays;
import java.util.Collections;
import java.util.List;

public final class ClubChecks {
    private static int passed;

    public static void main(String[] args) {
        List<Club.TeamEvent> events = Arrays.asList(
            new Club.Training("T1", 1, "2026-11-25T18:00", "2026-11-25T19:00"),
            new Club.TournamentMatch("M1", 1, "2026-11-25T20:00", "2026-11-25T21:00"),
            new Club.Training("T2", 2, "2026-11-25T18:00", "2026-11-25T19:00")
        );
        Club.ConflictPolicy policy = new Club.IntervalConflictPolicy();
        check("overlap", policy.conflicts(events, candidate("18:30", "19:30")), Arrays.asList("T1"));
        check("touching boundaries", policy.conflicts(events, candidate("19:00", "20:00")), Collections.emptyList());
        check("two sorted conflicts", policy.conflicts(events, candidate("18:30", "20:30")), Arrays.asList("M1", "T1"));
        rejected("empty interval", () -> candidate("19:00", "19:00"));
        Club.SummaryService service = new Club.SummaryService();
        check("empty summary", service.summarize(Collections.emptyList(), 1).toString(), "0,0,0,0,0,0");
        List<Club.MatchResult> rows = Arrays.asList(
            new Club.MatchResult("M1", 1, 2, 0), new Club.MatchResult("M2", 1, 1, 1),
            new Club.MatchResult("M3", 1, 0, 2), new Club.MatchResult("M4", 2, 3, 0)
        );
        check("team totals", service.summarize(rows, 1).toString(), "3,1,1,1,3,3");
        rejected("negative score", () -> new Club.MatchResult("M1", 1, -1, 0));
        System.out.println("Java: " + passed + " checks passed");
    }

    private static Club.Training candidate(String start, String end) {
        return new Club.Training("NEW", 1, "2026-11-25T" + start, "2026-11-25T" + end);
    }

    private static void check(String name, Object actual, Object expected) {
        if (!expected.equals(actual)) {
            throw new AssertionError(name + ": expected " + expected + ", got " + actual);
        }
        passed++;
    }

    private static void rejected(String name, Runnable operation) {
        try {
            operation.run();
        } catch (IllegalArgumentException expected) {
            passed++;
            return;
        }
        throw new AssertionError(name + ": invalid input accepted");
    }
}

