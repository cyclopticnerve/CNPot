#! /usr/bin/env python3
# ------------------------------------------------------------------------------
# Package : CNPot                                                  /          \
# Filename: develop.py                                            |     ()     |
# Date    : 12/10/2026                                            |            |
# Author  : cyclopticnerve                                        |   \____/   |
# License : WTFPLv2                                                \          /
# ------------------------------------------------------------------------------

"""
The develop script for this project.

This file sets up a virtual environment for developing the project. The main
purpose is to get the venv name right, install any requirements, and install
the project as an editable package in the venv.
"""

# ------------------------------------------------------------------------------
# Imports
# ------------------------------------------------------------------------------

# system imports
from pathlib import Path
import subprocess
import sys
from typing import Final

# ------------------------------------------------------------------------------
# Constants
# ------------------------------------------------------------------------------

# # get prj dir path
_P_DIR_PRJ: Final[Path] = Path(__file__).parent.resolve()

# folder/files names
_S_NAME_VENV: Final[str] = ".venv-cnpot"
_S_FILE_REQS: Final[str] = "requirements.txt"

# messages
_S_MSG_VENV: Final[str] = "Making venv folder... "
_S_MSG_REQS: Final[str] = "Installing requirements... "
_S_MSG_SELF: Final[str] = "Installing self in venv... "
_S_MSG_DONE: Final[str] = "Done"
_S_MSG_FAIL: Final[str] = "Failed"

# commands
_S_CMD_VENV: Final[str] = (
    "cd {};"  # _P_DIR_PRJ
    "python3 -m venv {}"  # _S_NAME_VENV
)
_S_CMD_REQS: Final[str] = (
    "cd {};"  # _P_DIR_PRJ
    ". {}/bin/activate;"  # _S_NAME_VENV
    "python3 -m pip install -r {}"  # _S_FILE_REQS
)
_S_CMD_SELF: Final[str] = (
    "cd {};"  # _P_DIR_PRJ
    ". {}/bin/activate;"  # _S_NAME_VENV
    "python3 -m pip install -e ."
)

# ------------------------------------------------------------------------------
# Public methods
# ------------------------------------------------------------------------------


# ------------------------------------------------------------------------------
# Do the thing
# ------------------------------------------------------------------------------
def main():
    """
    Do the thing

    Make the venv folder, install the requirements, and install the package in
    its own venv.
    """

    # make venv folder
    _do_command(_S_MSG_VENV, _S_CMD_VENV)

    # install reqs
    _do_command(_S_MSG_REQS, _S_CMD_REQS)

    # install self
    _do_command(_S_MSG_SELF, _S_CMD_SELF)

# ------------------------------------------------------------------------------
# Private methods
# ------------------------------------------------------------------------------


# ------------------------------------------------------------------------------
# Run a process
# ------------------------------------------------------------------------------
def _do_command(msg: str, cmd: str):
    """
    Run a process

    Args:
        msg: A string to print before running a process.
        cmd: The bash string to use as the input.

    A convenience function to print the current status, run a bash command, and
    print the results.
    """

    # print the opening line and leave the cursor at the end of the line
    print(msg, end="", flush=True)

    # the cmd to run
    # NB: format strings ignore options that exceed the number of positions -)
    s_cmd:str = cmd.format(_P_DIR_PRJ, _S_NAME_VENV, _S_FILE_REQS)

    # try to do the thing
    try:
        subprocess.run(
            s_cmd, check=True, shell=True, capture_output=True, text=True
        )
        print(_S_MSG_DONE)

    # something bad happened
    except subprocess.CalledProcessError as e:

        # print the bad thing
        print(_S_MSG_FAIL)
        print(e)
        print(e.stderr)

        # bye bye!
        sys.exit(-1)

# ------------------------------------------------------------------------------
# Code to run when called from command line
# ------------------------------------------------------------------------------
if __name__ == "__main__":

    # run  the main function
    main()

# -)
