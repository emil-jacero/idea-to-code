"""Start a named worker session of the chief of staff, or print the start line.

Call: python3 start_worker.py [--print] --name <project>/<run or session>
        --model <model> --effort <effort> --brief <path of the brief>
        --folder <folder to start in>

The start line is one line of shell words. The name comes first and again as the
name of Remote Control. The prompt is the last word, so the flag of Remote Control
never takes it. `claude` has no flag for the working folder, so the script starts
it with that folder as its working folder. The printed line leaves the folder out:
it is the line to run inside --folder.

Exit 0: the line was printed (with --print) or the session was started.
Exit 2: the name has the wrong form, or (without --print) the folder is not a folder
or the `claude` program is missing. No session starts.
Otherwise: the exit status of `claude`.
"""

import argparse
import shlex
import subprocess
import sys

FORM = "<project>/<run or session>"


def name_is_valid(name):
    """True for `<project>/<run or session>`: one slash, both sides filled, no white space."""
    if any(ch.isspace() for ch in name):
        return False
    parts = name.split("/")
    return len(parts) == 2 and all(parts)


def start_words(name, model, effort, brief):
    prompt = ("Load the skill idea-to-code:worker first. "
              "Then open your thread. Then read the brief at %s." % brief)
    return [
        "claude", "--bg",
        "--name", name,
        "--remote-control", name,
        "--model", model,
        "--effort", effort,
        prompt,
    ]


def run(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--print", dest="print_only", action="store_true",
                        help="print the start line and start no session")
    parser.add_argument("--name", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--effort", required=True)
    parser.add_argument("--brief", required=True)
    parser.add_argument("--folder", required=True)
    args = parser.parse_args(argv)

    if not name_is_valid(args.name):
        print("The name %r has the wrong form. It must be %s, with no space."
              % (args.name, FORM), file=sys.stderr)
        return 2

    words = start_words(args.name, args.model, args.effort, args.brief)
    if args.print_only:
        print(shlex.join(words))
        return 0

    try:
        return subprocess.run(words, cwd=args.folder).returncode
    except (FileNotFoundError, NotADirectoryError) as err:
        print("Cannot start the session: %s" % err, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(run())
