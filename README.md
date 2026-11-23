# COSC 329 • Personalized Bayesian Study Planner
Given one exam, three concept quizzes and a stress check-in, this command-line application estimates mastery and picks the most valuable study session that fits the calendar. Its four choices are rest, one hour of light review, two hours of moderate study, and five hours of intensive study.

**Project status.** The proposed one-person features are implemented: three difficulty and mastery estimates, exact Bayesian inference, action-specific expected utility, conflict-aware bookings, dated updates, and scenario comparisons. All four actions occur in the nine fictional cases. The mock workflow has been exercised end to end. The Google adapter passed request/response tests with a test double. Live OAuth consent and a real event insertion remain unverified. The model uses handcrafted probabilities and no training data.

**Start here.** Read Report.pdf for the mathematics, experiments and test results. Checklist.md records the original deficiencies and the final evidence. Presentation.md provides a four-minute walkthrough.

## Run on Windows
Install 64-bit Python 3.12, unzip the project, and open a terminal in the folder containing planner.py. PowerShell commands:

    py -3.12 -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt
    .\.venv\Scripts\python demo.py
    .\.venv\Scripts\python planner.py examples/checkins.json --days 4
    .\.venv\Scripts\python -m pytest -q

On macOS/Linux, use python3.12 -m venv .venv and replace .\.venv\Scripts\python with .venv/bin/python. Run all commands from this directory. Normal runs need no plotting software or office suite.

## Personalize a plan
Copy examples/checkins.json to my_exam.json. Set course, timezone (IANA name), exam (ISO timestamp with explicit UTC offset), stress (low/moderate/high) and exactly three concepts. Give each a name, difficulty (easy/hard), and correct and questions counts for its most recent quiz. Use 0 out of 0 for unassessed. A maximum of 100 questions per concept is supported. Quiz scores estimate mastery and order topics within each event.

Use one config per exam. --days N evaluates today and up to N-1 following dates, stopping on the exam date. Availability spans 09:00–20:00 local and ends at exam start. The current date starts at the later of now and 09:00. Each date gets at most one study block for this exam. Future dates use the school-day start for their prediction, or midnight if the exam precedes that start. Updates keyed by local date override stress and/or the full concepts array and carry forward. A new quiz replaces the previous snapshot. Remove updates for constant evidence. For ongoing use, run daily with the latest check-in. Already booked days are retained, so use a one-day horizon for daily adaptation.

Mock mode is the default. mock_now fixes the clock for repeatable examples; remove it to use the current time. mock_busy is a list of start/end pairs with UTC offsets. Mock bookings exist for one run; JSON output records the results. Re-run demo.py to regenerate the nine scenario traces and comparison CSV. To save the repeated plan:

    python planner.py examples/checkins.json --days 4 > results/multi_day.json

## Google Calendar
1. In Google Cloud, create/select a project, enable Google Calendar API, and configure the OAuth consent screen. If the external app is in testing, add your account as a test user.
2. Create an OAuth client of type Desktop app. Download its JSON and save as credentials.json beside planner.py. Keep credentials.json and token.json private.
3. Install optional dependencies with your virtual environment's Python: python -m pip install -r requirements-google.txt.
4. Set an actual future exam and matching local timezone in my_exam.json. Run python planner.py my_exam.json --google. Google mode uses the real clock and reads busy intervals from your primary calendar. It ignores mock_now and mock_busy.
5. Complete the browser consent flow. The program displays each proposed event and requests an exact YES before insertion. Decline to skip it. Rest leaves the calendar free of new planner events. To disconnect, revoke the app grant in your Google account and remove the local token.json.
6. A stable event ID identifies each course, exam timestamp and local day. Repeated calls retain existing bookings. Each insert rechecks availability. Concurrent third-party bookings can still race the insert. The program never edits or deletes events. To change a reserved day, review the existing booking yourself first.

Google documentation: https://developers.google.com/workspace/calendar/api/quickstart/python
Availability: https://developers.google.com/workspace/calendar/api/v3/reference/freebusy/query
Event creation: https://developers.google.com/workspace/calendar/api/v3/reference/events/insert

## Reproduce the evidence

With the project's virtual environment active, run these commands from the project directory. On Windows, you can use the explicit interpreter path shown above in place of python.

    python reproduce.py
    python -m pytest -v
    python -m pip check

The reproduction script runs the nine cases, the four-day CLI and the stress-weight experiment; these recreate the same figures without random sampling. The inference engine can differ in the last floating-point digits across processes; reported rounded values and decisions reproduce. It regenerates examples/checkins.json, so keep personal inputs under a different name. The core test run skips the two Google SDK contract tests. To run every test without credentials:

    python -m pip install -r requirements-google.txt
    python -m pytest -v

The reference run used 64-bit Linux, Python 3.12.14 and pyagrum 3.4.0. Both dependency lists installed successfully, including an installation into an empty virtual environment. results/environment.txt lists the resolved versions from the full run. Windows commands are provided for convenience; the executed platform was Linux. Example output from the mock cases:

    Struggling       intensive  COSC 329 | Intensive | Conditional probability
    Advanced         rest       No event
    Overloaded       light      COSC 329 | Light | Conditional probability

## Known limitations and bug status

A midnight exam previously made a multi-day run fail after earlier days had been processed. The planner now stops at that boundary. Study blocks must fit contiguously on one calendar in the 09:00–20:00 window. A competing client could still reserve a slot between the final free/busy query and insertion. Fixed weights, equal exam coverage, independent concepts and self-reported stress are modeling assumptions. No measured grade or stress outcomes are available. The program reevaluates future dates using supplied check-ins and retains existing bookings. It does not learn automatically from elapsed study time or coordinate competing exams.

## Files and features

| Path | Role |
|---|---|
| README.md, Checklist.md, Presentation.md | Setup and project status, before/after requirement audit, four-minute demo outline |
| Report.pdf, Report.docx | Primary submission and editable report in the full distribution |
| model.py | Ten-node graph, action durations, CPT generators, quiz and stress parameters |
| decision.py | Quiz likelihoods, variable elimination, mastery and pass queries, expected utilities |
| planner.py | JSON CLI, time bands via evaluate, feasible action ranking, dated updates and scheduling |
| calendar_api.py | In-memory calendar and Google desktop OAuth, free/busy, stable event IDs and insertion |
| demo.py, examples/checkins.json | All nine fixed profiles and the four-day input with busy times and dated evidence |
| sensitivity.py, reproduce.py | Stress-penalty experiment and single-command reproduction of simulations |
| test_planner.py | All test cases, inline fixtures, independent calculations and mocked API responses |
| requirements.txt, requirements-google.txt | Pinned direct dependencies for mock operation/testing and the additional Google client |
| .gitignore | Excludes credentials, tokens, local environments and caches |
| network.dot, network.png | Graphviz source and the rendered network |
| results/cpts.csv | Complete expansion of the network CPTs; tests check every cell against the running model |
| results/scenarios.json, results/comparison.csv | Evidence, posteriors, scores and events per scenario; 36 action comparisons |
| results/demo.txt, results/multi_day.json | Captured console summary and four-day planner CLI output |
| results/sensitivity.csv | Probabilities, utilities and selection for all four weights and actions |
| results/tests.txt, results/tests-core.txt, results/environment.txt | Full test transcript, core-only summary, resolved dependencies |

## Submission and source access

Upload Report.pdf to the Canvas PDF submission field. The private repository is https://github.com/KrishM2005/329Project. Give the grader read access if using that link. The PDF also includes the runnable source and evidence in an attachment named StudyPlanner-source.zip. Download the original PDF and use a desktop PDF reader’s Attachments pane to save it; extract it and open README.md. The embedded package omits the two report files to avoid nesting the report inside itself. The separate full distribution ZIP includes the source, report and editable document. If course settings or reader security block attachments, provide the ZIP through an instructor-approved channel or use the private repository with access granted.
