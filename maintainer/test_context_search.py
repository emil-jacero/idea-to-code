"""Tests of the keyword search (change context-leads, slice S5) and of its rerank (slice S6), run as subprocesses.

Expected values come from the spec context-search of the change (openspec/changes/context-leads/specs/
context-search/spec.md) and from the block "The search" of its interface sheet (## Interface sheet in
openspec/changes/context-leads/design.md):

    context-search find --run <run folder> [--all] [--type <type>]... [--limit <n>] [--rerank] [<text>]

A hit is one line, best first: `<id> <run> <type> <score> <summary or first words>`. Exit 0 with or without hits;
exit 2 for no run folder or an unknown option.

Each test runs `python3 skills/context/context-search.py find ...` in a scratch current folder that is no git
checkout, with HOME set to a scratch home, the GIT_* and CLAUDE_* variables removed, PLANNOTATOR_DATA_DIR an empty
scratch folder, CONTEXT_GH the stub gh of maintainer/fixtures/context/artifacts/gh in its mode `fail` and
CONTEXT_MODEL the stub model command of maintainer/fixtures/context/propose/model, so no test reaches a model,
GitHub, the network or a file of the owner. Standard input is always given (empty when the text is an argument),
so no call waits on the terminal.

The fixtures are in maintainer/fixtures/context/search/, made-up text only:

- `repeat-groups/`: a project of two run folders, the corpus with known repeat groups. `otter-den` is the earlier
  run (dated 2026-12-01) and `heron-nest` the later one (2026-12-08), the run of the call. Group A, the
  writing-for-agents skill: a `like` of `heron-nest` whose text is "use the writing-for-agents skill when writing
  skills", and a proposal of `otter-den` that says it again in other words. Group B, the badgers at dusk: a
  proposal of `otter-den` only. The other records of `heron-nest` (a lead about a heron, a decision, a question,
  a want) share at most a common word with the texts of the tests. The project is copied to a scratch project
  folder, so the run folders of the project are the folders next to the `--run` folder.
- `<name>.jsonl`: one log each, copied as the log of the scratch run folder `my-run`, for one scenario.

- `rerank.jsonl`: the log of the rerank tests: 20 proposals `r-6sq3k2awik<xx>` ("Trim the lantern wick of shed
  <n>") that share both words of "lantern wick", two `r-6sq3k2aglas<x>` ("Trim the lantern glass of shed <n>") of the
  same length that share only "lantern", so they rank 21st and 22nd, and the proposal on test names.
- `rerank-two.json`, `rerank-seven.json`, `rerank-none.json`: the replies of the stub model for the rerank.

A hit line is split on spaces; its first three words are the id, the run and the type, and its fourth is the
score, a number.

The rerank (slice S6) calls the model command of `CONTEXT_MODEL` through the model call of the core, which puts the
prompt, a blank line and the text on standard input with no shell. The interface sheet hides the rerank prompt, so
these tests fix the reply form that the prompt asks for (an assumption of slice S6, as the reply form of the
proposer was one of slice S1 of context-capture): one JSON object `{"picks": [<id>, ...]}`, the ids of the hits
that may say the same thing as the text, `{"picks": []}` when none does. The stub model is
maintainer/fixtures/context/propose/model (or `model-fail`), which appends each call as one JSON line
`{"argv": [...], "stdin": "..."}` to a calls file and prints its reply file.
"""
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTEXT = os.path.join(ROOT, "skills", "context")
SEARCH = os.path.join(CONTEXT, "context-search.py")
TYPES = os.path.join(CONTEXT, "context_core", "types")
FIXTURES = os.path.join(ROOT, "maintainer", "fixtures", "context")
SEARCH_FIXTURES = os.path.join(FIXTURES, "search")
MODEL_STUB = os.path.join(FIXTURES, "propose", "model")
NO_CANDIDATES = os.path.join(FIXTURES, "propose", "no-candidates.json")
GH_STUB = os.path.join(FIXTURES, "artifacts", "gh")
UNSET = ("CONTEXT_NOW", "CONTEXT_GH", "CONTEXT_MODEL", "PLANNOTATOR_DATA_DIR", "XDG_CONFIG_HOME")

# The corpus with known repeat groups.
CORPUS = "repeat-groups"
THIS_RUN, EARLIER_RUN = "heron-nest", "otter-den"
LIKE_A = "r-6sq5m4alikea"        # group A in this run: the like of the scenario "A repeat in other words is found"
EARLIER_A = "r-6sq3k2awrite"     # group A in the earlier run: a proposal
EARLIER_B = "r-6sq3k2aotter"     # group B, only in the earlier run: a proposal
EARLIER_B_SUMMARY = "Count the badgers at dusk, never at noon"
HERON_LEAD = "r-6sq5m4aleadh"    # a lead of this run: "The heron count skips the second pond"

# The record that every scenario log holds beside its own records, a proposal on test names.
OTHER = "r-6sq3k2aother"


def hits(done):
    """The hit lines of a call, each split on spaces."""
    return [line.split() for line in done.stdout.splitlines() if line.strip()]


def type_spec(name):
    with open(os.path.join(TYPES, "%s.yaml" % name), encoding="utf-8") as f:
        return yaml.safe_load(f)


class SearchCase(unittest.TestCase):
    """A scratch home, a scratch project `acme` with the run folder `my-run`, and a scratch current folder."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = os.path.realpath(tmp.name)
        self.home = os.path.join(self.tmp, "home")
        self.work = os.path.join(self.tmp, "work")
        self.data = os.path.join(self.tmp, "plannotator")
        self.runs = os.path.join(self.tmp, "runs")
        self.run_dir = os.path.join(self.runs, "acme", "my-run")
        for folder in (self.home, self.work, self.data, self.run_dir):
            os.makedirs(folder)

    def env(self):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("GIT_") and not k.startswith("CLAUDE_") and k not in UNSET}
        env["HOME"] = self.home
        env["PLANNOTATOR_DATA_DIR"] = self.data
        env["CONTEXT_MODEL"] = shlex.join([sys.executable, MODEL_STUB, os.path.join(self.tmp, "model-calls.jsonl"),
                                           NO_CANDIDATES])
        env["CONTEXT_GH"] = shlex.join([sys.executable, GH_STUB, os.path.join(self.tmp, "gh-calls.jsonl"), "fail",
                                        "acme/tools#42"])
        return env

    def find(self, run, *args, stdin=""):
        return subprocess.run([sys.executable, SEARCH, "find", "--run", run, *args], capture_output=True,
                              text=True, input=stdin, env=self.env(), cwd=self.work, timeout=60)

    def log(self, name):
        """Copy the scenario log `<name>.jsonl` as the log of `my-run`; returns the run folder."""
        shutil.copy(os.path.join(SEARCH_FIXTURES, "%s.jsonl" % name), os.path.join(self.run_dir, "log.jsonl"))
        return self.run_dir

    def corpus(self):
        """Copy the corpus project next to `acme`; returns its run folder of this run, `heron-nest`."""
        project = os.path.join(self.runs, CORPUS)
        shutil.copytree(os.path.join(SEARCH_FIXTURES, CORPUS), project)
        return os.path.join(project, THIS_RUN)

    def assert_done(self, done):
        self.assertEqual(done.returncode, 0, done.stderr)

    def assert_hit_lines(self, done):
        """Every line is a hit `<id> <run> <type> <score> ...` with a number as its score."""
        for words in hits(done):
            self.assertGreaterEqual(len(words), 4, done.stdout)
            self.assertRegex(words[0], r"^r-[a-z2-7]{12}$", done.stdout)
            try:
                float(words[3])
            except ValueError:
                self.fail("the fourth word of a hit is no score:\n%s" % done.stdout)


class RepeatInOtherWordsTest(SearchCase):
    """Scenario: A repeat in other words is found."""

    def test_the_like_is_the_first_hit_of_the_text_in_other_words(self):
        """Fails when a search of this run of the corpus on "invoke writing-for-agents once more and review the
        skills" does not exit 0 or its first line does not name the like "use the writing-for-agents skill when
        writing skills" of this run."""
        done = self.find(self.corpus(), "invoke writing-for-agents once more and review the skills")
        self.assert_done(done)
        self.assert_hit_lines(done)
        self.assertTrue(hits(done), "the search printed no hit")
        self.assertEqual(hits(done)[0][:3], [LIKE_A, THIS_RUN, "like"], done.stdout)


class SharedStemTest(SearchCase):
    """Scenario: Words with a shared stem match."""

    def test_reviews_finds_the_record_with_reviewing(self):
        """Fails when a search on "reviews" does not list the record that holds "reviewing" (and no other form
        of the word), or lists the record that shares no word with it."""
        done = self.find(self.log("stem"), "reviews")
        self.assert_done(done)
        ids = [words[0] for words in hits(done)]
        self.assertIn("r-6sq3k2arevwa", ids, done.stdout)
        self.assertNotIn(OTHER, ids, done.stdout)


class BestHitFirstTest(SearchCase):
    """Scenario: The best hit is first."""

    def test_the_record_that_shares_more_words_is_first_with_a_score_at_least_as_high(self):
        """Fails when, of two records that share words with "badger census sheet barn", the one that shares four
        is not on the first line and the one that shares one on the second, or the first score is lower than the
        second."""
        done = self.find(self.log("best-first"), "badger census sheet barn")
        self.assert_done(done)
        self.assert_hit_lines(done)
        found = hits(done)
        self.assertEqual([words[0] for words in found[:2]], ["r-6sq3k2abestx", "r-6sq3k2aponds"], done.stdout)
        self.assertGreaterEqual(float(found[0][3]), float(found[1][3]), done.stdout)


class TextFromStandardInputTest(SearchCase):
    """Scenario: The text comes from standard input."""

    def test_the_text_on_standard_input_gives_the_hits_of_the_same_text_as_the_argument(self):
        """Fails when a search with the text left out of the call and "heron pond" on standard input does not
        exit 0, or does not print the same lines as the search with "heron pond" as the argument, or those lines
        do not start with the heron lead."""
        run = self.corpus()
        given = self.find(run, "heron pond")
        self.assert_done(given)
        self.assertTrue(hits(given), "the search with the argument printed no hit")
        self.assertEqual(hits(given)[0][0], HERON_LEAD, given.stdout)
        piped = self.find(run, stdin="heron pond\n")
        self.assert_done(piped)
        self.assertEqual(piped.stdout, given.stdout)


class NoHitTest(SearchCase):
    """Scenario: No hit."""

    def test_a_text_that_no_record_shares_a_word_with_prints_nothing_and_exits_0(self):
        """Fails when a search of the corpus on "zeppelin quartz", words that no record holds, prints anything
        or does not exit 0."""
        done = self.find(self.corpus(), "zeppelin quartz")
        self.assert_done(done)
        self.assertEqual(done.stdout, "")


class QuoteWordTest(SearchCase):
    """Scenario: A word of the quote that the summary dropped."""

    def test_a_word_only_in_the_quote_finds_the_proposal(self):
        """Fails when a search on "writing-for-agents" does not find the proposal whose quote is "always run the
        writing-for-agents skill" and whose summary "analysis of skill structure" dropped the word."""
        done = self.find(self.log("quote-dropped"), "writing-for-agents")
        self.assert_done(done)
        self.assertIn(["r-6sq3k2aquote", "my-run", "proposal"], [words[:3] for words in hits(done)], done.stdout)


class MarkedFieldTest(SearchCase):
    """Scenario: A field that the type file marks."""

    def test_the_decision_type_file_marks_reason_as_searchable(self):
        """Fails when the type file of `decision` does not mark its field `reason` with `search: true`, which the
        scenario takes as given."""
        self.assertIs(type_spec("decision")["fields"]["reason"].get("search"), True)

    def test_a_word_only_in_the_reason_finds_the_decision(self):
        """Fails when a search on "marmalade", a word that a decision holds only in its `reason`, does not find
        the decision."""
        done = self.find(self.log("marked-field"), "marmalade")
        self.assert_done(done)
        self.assertIn(["r-6sq3k2ajarsd", "my-run", "decision"], [words[:3] for words in hits(done)], done.stdout)


class UnmarkedFieldTest(SearchCase):
    """Scenario: A field that the type file does not mark."""

    def test_a_word_only_in_an_unmarked_field_does_not_find_the_record(self):
        """Fails when the type file of `lead` marks its field `file`, or a search on "quokka", a word that a lead
        holds only in its `file`, finds the lead, while a search on "tally", a word of its text, does not find
        it."""
        self.assertIsNot(type_spec("lead")["fields"]["file"].get("search"), True,
                         "the scenario needs a field that the type file does not mark")
        run = self.log("unmarked-field")
        unmarked = self.find(run, "quokka")
        self.assert_done(unmarked)
        self.assertNotIn("r-6sq3k2aquokk", [words[0] for words in hits(unmarked)], unmarked.stdout)
        marked = self.find(run, "tally")
        self.assert_done(marked)
        self.assertIn("r-6sq3k2aquokk", [words[0] for words in hits(marked)], marked.stdout)


class ThisRunOnlyTest(SearchCase):
    """Scenario: This run only."""

    def test_a_record_of_an_earlier_run_is_not_found_without_all(self):
        """Fails when a search of this run on "badgers dusk", which only a record of the earlier run matches,
        prints anything or does not exit 0."""
        done = self.find(self.corpus(), "badgers dusk")
        self.assert_done(done)
        self.assertEqual(done.stdout, "")


class EveryRunTest(SearchCase):
    """Scenario: Every run."""

    def test_with_all_the_record_of_the_earlier_run_is_printed_with_its_run(self):
        """Fails when the same search with `--all` does not exit 0, or its first line is not the proposal of the
        earlier run `otter-den`, named with that run, its type, a score and its summary."""
        done = self.find(self.corpus(), "--all", "badgers dusk")
        self.assert_done(done)
        self.assert_hit_lines(done)
        self.assertTrue(hits(done), "the search with --all printed no hit")
        self.assertEqual(hits(done)[0][:3], [EARLIER_B, EARLIER_RUN, "proposal"], done.stdout)
        self.assertIn(EARLIER_B_SUMMARY, done.stdout.splitlines()[0])


EIGHT = ["r-6sq3k2alan" + s for s in ("aa", "bb", "cc", "dd", "ee", "ff", "gg", "hh")]


class LimitTest(SearchCase):
    """Scenarios: The default limit; A given limit."""

    def test_eight_matches_and_no_limit_print_five_lines(self):
        """Fails when a search on "lantern", which eight records match, prints other than five hit lines with
        no `--limit`."""
        done = self.find(self.log("eight-matches"), "lantern")
        self.assert_done(done)
        self.assert_hit_lines(done)
        self.assertEqual(len(done.stdout.splitlines()), 5, done.stdout)
        self.assertTrue(set(words[0] for words in hits(done)) <= set(EIGHT), done.stdout)

    def test_limit_2_prints_two_lines(self):
        """Fails when the same search with `--limit 2` does not exit 0 or prints other than two hit lines."""
        done = self.find(self.log("eight-matches"), "--limit", "2", "lantern")
        self.assert_done(done)
        self.assert_hit_lines(done)
        self.assertEqual(len(done.stdout.splitlines()), 2, done.stdout)
        self.assertTrue(set(words[0] for words in hits(done)) <= set(EIGHT), done.stdout)


DECISION, QUESTION = "r-6sq3k2adecis", "r-6sq3k2aquesl"


class TypeFilterTest(SearchCase):
    """Scenario: A type filter."""

    def test_type_decision_prints_only_the_decision(self):
        """Fails when a search on "lantern", which a decision and a question both match, with `--type decision`
        does not exit 0, or prints a line of another type, or does not print the decision."""
        done = self.find(self.log("two-types"), "--type", "decision", "lantern")
        self.assert_done(done)
        self.assert_hit_lines(done)
        self.assertEqual([words[:3] for words in hits(done)], [[DECISION, "my-run", "decision"]], done.stdout)

    def test_type_may_be_repeated(self):
        """Fails when the same search with `--type decision --type question` does not print both the decision
        and the question, and nothing else."""
        done = self.find(self.log("two-types"), "--type", "decision", "--type", "question", "lantern")
        self.assert_done(done)
        self.assert_hit_lines(done)
        self.assertEqual(sorted(words[0] for words in hits(done)), sorted([DECISION, QUESTION]), done.stdout)


class NoRunFolderTest(SearchCase):
    """Scenario: Search with no run folder."""

    def test_a_run_that_is_no_folder_exits_2_and_names_it_with_all(self):
        """Fails when a search with `--all` and a `--run` that is no folder does not exit 2, prints a hit, or
        does not name the missing path on standard error."""
        missing = os.path.join(self.runs, "acme", "no-such-run")
        done = self.find(missing, "--all", "lantern")
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertIn(missing, done.stderr)

    def test_a_run_that_is_no_folder_exits_2_with_the_text_on_standard_input(self):
        """Fails when a search with the text on standard input and a `--run` that is no folder does not exit 2
        or does not name the missing path on standard error."""
        missing = os.path.join(self.runs, "acme", "no-such-run")
        done = self.find(missing, "--type", "decision", stdin="lantern\n")
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertIn(missing, done.stderr)


class UnknownOptionTest(SearchCase):
    """Scenario: An unknown option."""

    def test_an_option_it_does_not_have_exits_2_and_is_named(self):
        """Fails when a search with the options it has (`--limit 2`, `--type decision`, `--all`) and one it does
        not have (`--colour red`) does not exit 2, prints a hit, or does not name `--colour` on standard
        error."""
        done = self.find(self.log("two-types"), "--limit", "2", "--type", "decision", "--all", "--colour", "red",
                         "lantern")
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertIn("--colour", done.stderr)


class DoneWhenTest(SearchCase):
    """Done when: `context-search find` ranks the records of one run or of every run by keywords, with the limit
    and the type filter, and exits 2 on a wrong call."""

    def test_every_run_with_a_type_and_a_limit_prints_the_best_record_of_that_type(self):
        """Fails when a search of the corpus on "writing-for-agents skill dusk", which both proposals of the
        earlier run match (group A on four words, group B on "dusk"), with `--all --type proposal --limit 1` does
        not print exactly one line, the proposal of group A, or the same search of this run alone with
        `--type like --limit 1` does not print exactly the like of group A."""
        run = self.corpus()
        every = self.find(run, "--all", "--type", "proposal", "--limit", "1", "writing-for-agents skill dusk")
        self.assert_done(every)
        self.assertEqual([words[:3] for words in hits(every)], [[EARLIER_A, EARLIER_RUN, "proposal"]], every.stdout)
        this = self.find(run, "--type", "like", "--limit", "1", "writing-for-agents skill dusk")
        self.assert_done(this)
        self.assertEqual([words[:3] for words in hits(this)], [[LIKE_A, THIS_RUN, "like"]], this.stdout)

    def test_a_limit_that_is_no_number_is_a_wrong_call(self):
        """Fails when a search with `--limit two` does not exit 2, prints a hit, or does not name the bad value
        `two` on standard error (a refusal of `--limit` as an unknown option names no value, so it does not
        pass)."""
        done = self.find(self.log("eight-matches"), "--limit", "two", "lantern")
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertIn("two", done.stderr)


# Fix round 1 of context-leads, verify finding 5. The fixture project equal-score/ (made-up text) holds two run
# folders, each with one `like` of the same text, so the two have the same score for any text: `zeta`, whose
# like was written first (2026-12-01), and `alpha`, whose like was written later (2026-12-05). The run whose
# name sorts last holds the record written first.
EQUAL_SCORE = "equal-score"
EARLIER_WRITTEN = ("r-6sq3k2azetal", "zeta")
LATER_WRITTEN = ("r-6sq6n5alphal", "alpha")


class EqualScoreTest(SearchCase):
    """The spec gives the hits best first; the order of equal scores is the one of skills/context/REFERENCE.md, 5.8
    ("of equal scores, the record written first"), which the owner kept in fix round 1: every run of the project is
    read by one function that orders the records by when they were written, so the run folder names do not set the
    order."""

    def project(self):
        project = os.path.join(self.runs, EQUAL_SCORE)
        shutil.copytree(os.path.join(SEARCH_FIXTURES, EQUAL_SCORE), project)
        return project

    def test_with_all_of_equal_scores_the_record_written_first_comes_first(self):
        """Fails when `find --all` orders the records of equal score by the name of their run folder, so the like of `alpha`, written later, is printed before the like of `zeta`, written first."""
        project = self.project()
        for run in ("alpha", "zeta"):
            with self.subTest(run_of_the_call=run):
                done = self.find(os.path.join(project, run), "--all", "gamma lantern")
                self.assert_done(done)
                self.assert_hit_lines(done)
                found = hits(done)
                self.assertEqual(len(found), 2, done.stdout)
                self.assertEqual(found[0][3], found[1][3], "the two likes of the same text have other scores")
                self.assertEqual([tuple(h[:2]) for h in found], [EARLIER_WRITTEN, LATER_WRITTEN], done.stdout)


# The rerank (slice S6).
WICK = ["r-6sq3k2awik" + c * 2 for c in "abcdefghijklmnopqrst"]   # the 20 top keyword hits of "lantern wick"
GLASS = ["r-6sq3k2aglasa", "r-6sq3k2aglasb"]                      # the 21st and 22nd hits
PICK_TWO = ["r-6sq3k2awikrr", "r-6sq3k2awiktt"]                   # the picks of rerank-two.json, 18th and 20th
PICK_SEVEN = ["r-6sq3k2awik" + c * 2 for c in "acegikm"]          # the picks of rerank-seven.json
MODEL_FAIL = os.path.join(FIXTURES, "propose", "model-fail")


class RerankCase(SearchCase):
    """The scratch case of the search, with the log `rerank.jsonl` and a stub model that answers a reply file."""

    def setUp(self):
        super().setUp()
        self.calls_file = os.path.join(self.tmp, "rerank-calls.jsonl")
        self.model_command = None      # None: CONTEXT_MODEL left unset
        self.path = None               # None: PATH as the test process has it
        self.run = self.log("rerank")

    def answer(self, reply, stub=MODEL_STUB):
        """Name the stub model `stub` by CONTEXT_MODEL, answering the reply file `reply` of the search fixtures."""
        self.model_command = shlex.join([sys.executable, stub, self.calls_file,
                                         os.path.join(SEARCH_FIXTURES, reply)])

    def model_off(self):
        """No CONTEXT_MODEL, and a PATH of one empty folder, so `claude` is not on it."""
        self.model_command = None
        empty = os.path.join(self.tmp, "empty-bin")
        os.makedirs(empty, exist_ok=True)
        self.path = empty

    def env(self):
        env = super().env()
        env.pop("CONTEXT_MODEL", None)
        if self.model_command is not None:
            env["CONTEXT_MODEL"] = self.model_command
        if self.path is not None:
            env["PATH"] = self.path
        return env

    def calls(self):
        if not os.path.exists(self.calls_file):
            return []
        with open(self.calls_file, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def assert_may_repeat_lines(self, done):
        """Every line of standard output is a hit line marked `may repeat`."""
        self.assert_hit_lines(done)
        for line in done.stdout.splitlines():
            self.assertIn("may repeat", line, done.stdout)

    def fallback_line(self, done, plain):
        """The one line, on standard output or standard error, beside the keyword hits `plain` of the same search
        without `--rerank`; fails unless standard output holds exactly those hits, in their order, and one line
        more at most."""
        plain_lines = plain.stdout.splitlines()
        out = done.stdout.splitlines()
        self.assertEqual([line for line in out if line in plain_lines], plain_lines,
                         "the keyword hits are not printed as the search without --rerank prints them:\n%s"
                         % done.stdout)
        extra = [line for line in out if line not in plain_lines]
        extra += [line for line in done.stderr.splitlines() if line.strip()]
        self.assertEqual(len(extra), 1, "not one line beside the keyword hits:\n%s\n--\n%s"
                         % (done.stdout, done.stderr))
        return extra[0]


class ModelPicksAmongTheHitsTest(RerankCase):
    """Scenario: The model picks among the hits."""

    def test_two_picks_of_20_hits_print_two_lines_marked_may_repeat(self):
        """Fails when a search on "lantern wick" with `--rerank`, whose stub model picks the 18th and the 20th of
        the 20 top hits, does not exit 0, does not call the model once, or does not print exactly two lines, the
        two picks, each marked `may repeat`."""
        self.answer("rerank-two.json")
        done = self.find(self.run, "--rerank", "lantern wick")
        self.assert_done(done)
        self.assertEqual(len(self.calls()), 1, "the rerank is not one model call")
        self.assertEqual(len(done.stdout.splitlines()), 2, done.stdout)
        self.assert_may_repeat_lines(done)
        self.assertEqual(sorted(words[0] for words in hits(done)), sorted(PICK_TWO), done.stdout)
        for words in hits(done):
            self.assertEqual(words[1:3], ["my-run", "proposal"], done.stdout)

    def test_the_one_call_holds_the_top_20_hits_and_not_the_21st(self):
        """Fails when the one model call of the rerank does not name each of the 20 top keyword hits of "lantern
        wick" on its standard input, or names the 21st or the 22nd hit, which share only "lantern"."""
        self.answer("rerank-two.json")
        done = self.find(self.run, "--rerank", "lantern wick")
        self.assert_done(done)
        calls = self.calls()
        self.assertEqual(len(calls), 1, "the rerank is not one model call")
        sent = calls[0]["stdin"]
        for rid in WICK:
            self.assertIn(rid, sent, "a top 20 hit is not sent to the model")
        for rid in GLASS:
            self.assertNotIn(rid, sent, "a hit below the top 20 is sent to the model")

    def test_seven_picks_print_at_most_five(self):
        """Fails when a rerank whose stub model picks seven hits does not exit 0, or prints other than five lines,
        each one of the seven picks and marked `may repeat`."""
        self.answer("rerank-seven.json")
        done = self.find(self.run, "--rerank", "lantern wick")
        self.assert_done(done)
        self.assertEqual(len(done.stdout.splitlines()), 5, done.stdout)
        self.assert_may_repeat_lines(done)
        self.assertTrue(set(words[0] for words in hits(done)) <= set(PICK_SEVEN), done.stdout)


class ModelPicksNoneTest(RerankCase):
    """Scenario: The model picks none."""

    def test_a_reply_with_no_pick_prints_nothing_and_exits_0(self):
        """Fails when a rerank whose stub model answers that no hit matches does not exit 0, does not call the
        model once, or prints anything on standard output."""
        self.answer("rerank-none.json")
        done = self.find(self.run, "--rerank", "lantern wick")
        self.assert_done(done)
        self.assertEqual(len(self.calls()), 1, "the rerank is not one model call")
        self.assertEqual(done.stdout, "")


class ModelGetsTheTextOnStandardInputTest(RerankCase):
    """Scenario: The model gets the text on standard input."""

    def test_shell_characters_reach_the_model_unchanged_and_run_nothing(self):
        """Fails when a rerank on a text with a quote, a dollar sign, a command substitution and a semicolon does
        not exit 0, does not give the stub model that text unchanged on its standard input, gives the stub
        arguments beyond the words of CONTEXT_MODEL, or runs a part of the text, which would make a marker
        file."""
        marker = os.path.join(self.tmp, "ran")
        text = "lantern wick \"it's\" $HOME $(touch %s) `touch %s` ; touch %s" % (marker, marker, marker)
        self.answer("rerank-two.json")
        done = self.find(self.run, "--rerank", text)
        self.assert_done(done)
        calls = self.calls()
        self.assertEqual(len(calls), 1, "the rerank is not one model call")
        self.assertIn(text, calls[0]["stdin"])
        self.assertEqual(calls[0]["argv"], [MODEL_STUB, self.calls_file,
                                            os.path.join(SEARCH_FIXTURES, "rerank-two.json")])
        self.assertFalse(os.path.exists(marker), "a part of the text ran as a command")


class ModelOffTest(RerankCase):
    """Scenario: The model is off."""

    def test_no_model_prints_the_keyword_hits_and_one_line_that_the_rerank_is_off(self):
        """Fails when a rerank with no CONTEXT_MODEL and no `claude` on the PATH does not exit 0, does not print
        the keyword hits of the same search without `--rerank` (five of the 20 top hits, none marked `may
        repeat`), or does not say in exactly one more line that the rerank is off."""
        self.model_off()
        plain = self.find(self.run, "lantern wick")
        self.assert_done(plain)
        self.assertEqual(len(plain.stdout.splitlines()), 5, plain.stdout)
        self.assertTrue(set(words[0] for words in hits(plain)) <= set(WICK), plain.stdout)
        done = self.find(self.run, "--rerank", "lantern wick")
        self.assert_done(done)
        line = self.fallback_line(done, plain)
        self.assertIn("rerank", line.lower())
        self.assertIn("off", line.lower())
        self.assertNotIn("may repeat", done.stdout)


class ModelCommandFailsTest(RerankCase):
    """Scenario: The model command fails."""

    def test_a_failed_model_prints_the_keyword_hits_with_the_same_line(self):
        """Fails when a rerank whose model command exits 3 (with a good reply on its standard output) does not
        exit 0, is not one model call, does not print the keyword hits of the same search without `--rerank`
        and nothing marked `may repeat`, or does not print the same one line as a rerank with the model off."""
        self.model_off()
        off = self.find(self.run, "--rerank", "lantern wick")
        self.path = None
        self.answer("rerank-two.json", stub=MODEL_FAIL)
        plain = self.find(self.run, "lantern wick")
        self.assert_done(plain)
        done = self.find(self.run, "--rerank", "lantern wick")
        self.assert_done(done)
        self.assertEqual(len(self.calls()), 1, "the rerank is not one model call")
        self.assertNotIn("may repeat", done.stdout)
        line = self.fallback_line(done, plain)
        self.assert_done(off)
        self.assertEqual(line, self.fallback_line(off, plain), "not the line of a rerank with the model off")


def tree(folder):
    """Each file under `folder`, by its path, with its bytes."""
    found = {}
    for top, _dirs, files in os.walk(folder):
        for name in files:
            path = os.path.join(top, name)
            with open(path, "rb") as f:
                found[os.path.relpath(path, folder)] = f.read()
    return found


class LogUnchangedTest(RerankCase):
    """Scenario: The log is unchanged."""

    def test_a_rerank_leaves_the_log_and_every_file_as_before(self):
        """Fails when a rerank that picks two hits does not exit 0 with two lines marked `may repeat`, or the log
        file is not byte for byte as before, or a file under the run folders, the scratch home, the Plannotator
        data folder or the current folder is written, changed or removed."""
        self.answer("rerank-two.json")
        log_file = os.path.join(self.run, "log.jsonl")
        with open(log_file, "rb") as f:
            log_before = f.read()
        folders = (self.runs, self.home, self.data, self.work)
        before = [tree(folder) for folder in folders]
        done = self.find(self.run, "--rerank", "lantern wick")
        self.assert_done(done)
        self.assertEqual(len(done.stdout.splitlines()), 2, done.stdout)
        self.assert_may_repeat_lines(done)
        with open(log_file, "rb") as f:
            self.assertEqual(f.read(), log_before, "the log changed")
        self.assertEqual([tree(folder) for folder in folders], before, "the search wrote a file")


if __name__ == "__main__":
    unittest.main()
