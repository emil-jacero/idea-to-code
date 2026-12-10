"""Migrate the i2c.yaml of a folder to the current version.

Call: python3 migrate_config.py --root <folder> [--set <key>=<value> ...] [--dry-run]

A stub: the tests of slice S3 of the change config-form come first.
"""

import argparse
import sys


def run(argv=None):
    parser = argparse.ArgumentParser(description="Migrate the i2c.yaml of a folder.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--set", action="append", default=[])
    parser.add_argument("--dry-run", action="store_true")
    parser.parse_args(argv)
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(run())
