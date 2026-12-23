# After the last slice

Run the whole suite and the docs pass first, then write the report. These make the stage Whole suite and docs.

### The docs pass

Run the whole suite with `runner.py run test --run <run folder> --stage "Whole suite and docs"` before the docs writer starts. A failure takes the branch Trouble ([FAILURES.md](FAILURES.md)).

After the last code commit, start one fresh sub-agent, the docs writer, with the brief Docs writer of [BRIEFS.md](BRIEFS.md). It runs at the size `medium`. The docs writer reads the whole diff of the build and the change folder, and corrects each doc that the change made false or incomplete.

The docs writer changes no code and no test file. The build makes one docs commit for its work, after the last code commit and before the commit of the build report. Load the `idea-to-code:commit` skill for it. The docs commit carries `slices/S<n>.md` of the last slice, the summary that the drafter wrote and the session sent. When no doc changed, the build makes no docs commit, and the commit of the build report carries that file.

After the docs commit (or, when no doc changed, after the docs pass), run the test command with `runner.py run test --run <run folder> --stage "Whole suite and docs"` and the check command with `runner.py run check --run <run folder> --stage "Whole suite and docs"`. When one fails, start a fresh docs writer once more, with the failure in its brief, and make the docs commit again. When the failure stays after that, put it to the owner as one question in the form of the `idea-to-code:grilling` skill, with the output of the failing command. Write no build report before the answer.

### The report

Report to the owner:

- the default branch of the build, as the line `Base: <branch>`;
- each slice with its commits (hash and title);
- every assumption the writers listed, with the question it answered;
- every bug fixed, every fix slice and every lead;
- every disputed test, with its ruling (by the spec or by the owner) and its correction commit, if any;
- every guard test, with the scenario that it guards;
- every base failure and every checkout failure, with the owner's answer, and each changed form that a command ran in;
- every check that failed (red check, test lock, test command, check command), with its slice, its round and what was restored or retried;
- every stop of the build, with its cause and the owner's answer; a resume counts as a stop; a stopped run writes no file ([FAILURES.md](FAILURES.md), The build report of a stopped run);
- the `Project rules:` line that the `idea-to-code:commit` skill gave, once for the build;
- the `Check command:` line that the `idea-to-code:commit` skill gave at the code commits, once for the build;
- the summary file of each slice, as its path `slices/S<n>.md`; and
- the docs commit (hash and title), or the line that no doc changed. The build report names the docs commit, or says that no doc changed.

Write the same report to `build-report.md` in the change folder, and commit it after the last code commit. When no doc changed and the build made no docs commit, that commit also carries `slices/S<n>.md` of the last slice. Take it from `build-record.md` and the numbers ([CHECKS.md](CHECKS.md), The build record). Put the record line of each answer Keep it out or Run it changed on a base failure under the heading `### Answers` at the end of the report, in the form that [CHECKS.md](CHECKS.md) gives under Answers in the build report. Load the `idea-to-code:commit` skill for that commit. When the check command fails at that commit, follow [CHECKS.md](CHECKS.md), A failed check at the report commit.

End the build with the hand-over of three lines: what was built, the docs and the tests, and what comes next. Word it in the form The hand-over of a build in `MESSAGES.md` of the `idea-to-code:writing-for-owner` skill, and send it with `context-send say --run <run folder> --file <text file> --attach build-report.md`. With Plannotator off it goes to the chat, after the report. The docs pass and the whole suite send no message of their own.

The next step is verify: name `/idea-to-code:verify <change>`, and tell the owner to run it in a fresh session. Do not start verify in this session, so that verify reads the work without the context that wrote it. A session that goes on by itself starts the sub-agents of verify, as the `AUTONOMY.md` of the `idea-to-code:grilling` skill says.

Done when the report is shown, `build-report.md` is committed, and the hand-over is sent.
