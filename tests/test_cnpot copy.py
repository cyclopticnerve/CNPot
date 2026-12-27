#! /usr/bin/env python3
# ------------------------------------------------------------------------------
# Package : CNPot                                                  /          \
# Filename: test_cnpot.py                                         |     ()     |
# Date    : 12/10/2026                                            |            |
# Author  : cyclopticnerve                                        |   \____/   |
# License : WTFPLv2                                                \          /
# ------------------------------------------------------------------------------

"""
A unittest file to pummel cnpot into submission.

It tests all the possible values of each parameter, but not in a matrix. It
only does one at a time, since 'all' would take like x^y, where x is the number
of possible inputs, and y is the number of tests. So we do them one at a time,
to keep my laptop from fucking off into low earth orbit.
"""

# ------------------------------------------------------------------------------
# Imports
# ------------------------------------------------------------------------------

# system imports
from pathlib import Path
import sys
import unittest

# local imports
_P_DIR_PRJ = Path(__file__).parents[1].resolve()  # CNPot
_P_DIR_SRC = _P_DIR_PRJ / "src"
sys.path.insert(0, str(_P_DIR_SRC))

import cnpot  # pylint: disable=wrong-import-position

# ------------------------------------------------------------------------------
# Public classes
# ------------------------------------------------------------------------------


# ------------------------------------------------------------------------------
# The public class to do testing
# ------------------------------------------------------------------------------
class TestCNPot(unittest.TestCase):
    """
    The public class to do testing

    Do the testing of the public class.
    """

    # --------------------------------------------------------------------------
    # Public methods
    # --------------------------------------------------------------------------

    # --------------------------------------------------------------------------
    # Test the project_dir parameter
    # --------------------------------------------------------------------------
    def test_project_dir(self):
        """
        Test the project_dir parameter
        """

        # project_dir
        for val in [
            #
            # oblig
            None,
            #
            # funky Paths
            Path(),
            Path(""),
            Path("."),
            Path(".."),
            #
            # good Paths
            Path("tests/MyProject/src"),  # relative
            Path.home()
            / "Documents/Projects/Python/CNPot/tests/MyProject",  # absolute
            #
            # bad Paths
            Path("cnpot.json"),  # relative
            Path.home() / "foo",  # absolute
        ]:

            # context
            print()
            print("//////////////////////////////////////////////////////////")
            print(f"using project_dir: {val}")
            print("//////////////////////////////////////////////////////////")

            # run with params
            with self.subTest(val=val):
                cnpot.main(val, [] , [], "cp", "ver", "bugs")

    # --------------------------------------------------------------------------
    # Test the sources parameter
    # --------------------------------------------------------------------------
    def test_sources(self):
        """
        Test the sources parameter

        When we run this test, it should always assume project_dir has been
        fixed. We already have the path to the project, so use that.
        Note that this might scan your venv, so you will see "TOO MANY
        SOURCES".
        """

        # TODO: test all good/bad rel/abs str/Path in single or array

        # sources
        for val in [
            #
            # oblig
            None,
            #
            # the emptiness
            [],
            [""],
            ["", ""],
            [Path("")],
            #
            # good strings
            ["tests/MyProject", ""],  # use first obvs, second = cwd, ignore?
            #
            # bad strings
            ["foo"],
        ]:

            # context
            print()
            print("//////////////////////////////////////////////////////////")
            print(f"using sources: {val}")
            print("//////////////////////////////////////////////////////////")

            # run with params
            # always run from a known project_dir, in this case the CNPot dir
            with self.subTest(val=val):
                cnpot.main(_P_DIR_PRJ, val
                cnpot.main(_P_DIR_PRJ, val, [], "cp", "ver", "bugs"))

    # --------------------------------------------------------------------------
    # Test the langs parameter
    # --------------------------------------------------------------------------
    def test_langs(self):
        """
        Test the langs parameter
        """

        # langs
        for val in [
            None,
            [],  # []
            [""],
            ["es"],
            ["es", ""],
        ]:
            # context
            print()
            print("//////////////////////////////////////////////////////////")
            print(f"using langs: {val}")
            print("//////////////////////////////////////////////////////////")

            # run with params
            with self.subTest(val=val):
                cnpot.main(_P_DIR_PRJ, "tests/MyProject", val)

    # --------------------------------------------------------------------------
    # Test the comments parameter
    # --------------------------------------------------------------------------
    # @unittest.skipIf(not _B_TEST_CMT, "skipping comments test")
    def test_comments(self):
        """
        Test the comments parameter
        """

        # comments
        for val in [
            None,  # no comments
            "",  # all comments
            "I18N",  # only these comments
            "foo",  # not found
        ]:
            with self.subTest(val=val):
                cnpot.main(_P_DIR_PRJ, "tests/MyProject", comments=val)

    # --------------------------------------------------------------------------
    # Test the desk_in parameter
    # --------------------------------------------------------------------------
    # @unittest.skipIf(not _B_TEST_DESK_IN, "skipping desk_in test")
    def test_desk_in(self):
        """
        Test the desk_in parameter
        """

        # desk_in
        for val in [
            None,  # ignore
            "",  # cwd, warn, None
            Path("tests/MyProject/src"),  # dir, warn, None
            (
                Path.home()
                / "Documents/Projects/Python/CNPot/tests/MyProject/"
                "src/gui/desktop/template.desktop"
            ),
            "src/gui/desktop/template.desktop",
        ]:
            with self.subTest(val=val):
                cnpot.main("tests/MyProject", desk_in=val)

    # --------------------------------------------------------------------------
    # Test the desk_out parameter
    # --------------------------------------------------------------------------
    # @unittest.skipIf(not _B_TEST_DESK_OUT, "skipping desk_out test")
    def test_desk_out(self):
        """
        Test the desk_out parameter
        """

        # desk_out
        for val in [
            None,
            "",
            Path("src"),
            Path.home() / "Documents/CNPot.desktop",
            "src/gui/desktop/CNPot.desktop",
        ]:
            with self.subTest(val=val):
                cnpot.main(
                    "tests/MyProject",
                    desk_in="src/gui/desktop/template.desktop",
                    desk_out=val,
                )


# ------------------------------------------------------------------------------
# Code to run when called from command line
# ------------------------------------------------------------------------------
if __name__ == "__main__":

    # run  the main function
    unittest.main()

# -)
