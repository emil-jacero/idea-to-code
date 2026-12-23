#!/usr/bin/env python3
"""The `hostname` of the sandbox image: the agent user lacks the privilege to set a hostname, so
this runs `sudo -n /bin/hostname` with its own arguments. The sudoers rule limits it to an `i2c-` name."""
import os
import sys

os.execvp("sudo", ["sudo", "-n", "/bin/hostname", *sys.argv[1:]])
