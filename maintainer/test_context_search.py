"""Tests of the keyword search of the context system (change context-leads, slice S5), run as subprocesses.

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

A hit line is split on spaces; its first three words are the id, the run and the type, and its fourth is the
score, a number.
"""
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


if __name__ == "__main__":
    unittest.main()
