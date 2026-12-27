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

# This is the only project_dir that is valid
# use it for all following tests
_P_DIR_PRJ = Path.home() / "Documents/Projects/Python/CNPot/tests/MyProject"

# ------------------------------------------------------------------------------
# Public classes
# ------------------------------------------------------------------------------


# ------------------------------------------------------------------------------
# The public class to do testing
# ------------------------------------------------------------------------------
class TestCNPot(unittest.TestCase):
    """
    The public class to do testing.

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
            # NB: CWD IS ALWAYS CNPot!?!?
            Path(),
            Path(""),
            Path("."),
            Path(".."),
            #
            # good Paths
            Path("tests/MyProject/src"),  # relative
            # NB: this is the only one that should work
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
                cnpot.main(val, [], [], "cp", "ver", "bugs")

    # --------------------------------------------------------------------------
    # Test the sources parameter
    # --------------------------------------------------------------------------
    def test_sources(self):
        """
        Test the sources parameter

        When we run this test, it should always assume **project_dir** has been
        fixed. We already have the path to the project. BUT!!! that will scan
        our .venv and THAT IS BAD!!! So set project_dir to the current project
        dir (which for this project is parents[1]), and add sources relative to
        that folder.
        """

        print(Path("").resolve())

        # sources
        for val in [
            #
            # # oblig
            # None,  # [project_dir]
            # #
            # # the emptiness
            # [], # [project_dir]
            #
            # good dir Paths
            [Path("")],  # rel, CNPot
            # [Path("src")],  # relative
            # [
            #     Path.home()
            #     / "Documents/Projects/Python/CNPot/tests/MyProject/src"
            # ],  # absolute
            # #
            # # bad dir Paths
            # [Path("tests/MyProject/foo")],  # relative
            # [Path.home() / "foo"],  # absolute
            #
            # good file Paths
            # [Path("../__init__.py")],  # relative
            # [
            #     Path.home()
            #     / "Documents/Projects/Python/CNPot/tests/__init__.py"
            # ],  # absolute
            # #
            # # bad file Paths
            # [Path("tests/foo.bar")],  # relative
            # [Path.home() / "foo.bar"],  # absolute
            # #
            # # invalid file Paths (exist but not in exts)
            # [Path("tests/MyProject/foo.bar")],  # relative
            # [
            #     Path.home()
            #     / "Documents/Projects/Python/CNPot/tests/MyProject/foo.bar"
            # ],  # absolute
        ]:

            # context
            print()
            print("//////////////////////////////////////////////////////////")
            val2 = []
            if val:
                for item in val:
                    if item:
                        p = Path(item).resolve()
                        val2.append(p)
                print(f"using sources: {val2}")
            else:
                print("using sources: None")
            print("//////////////////////////////////////////////////////////")

            # run with params
            with self.subTest(val=val):
                cnpot.main(_P_DIR_PRJ, val, [], "cp", "ver", "bugs")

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
            [],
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
                cnpot.main(_P_DIR_PRJ, [], val, "cp", "ver", "bugs")

    # --------------------------------------------------------------------------
    # Test the comments parameter
    # --------------------------------------------------------------------------
    def test_comments(self):
        """
        Test the comments parameter
        """

        # comments
        for val in [
            None,  # no comments
            "",  # all comments
            "I18N",  # only these comments
            "foo",  # not found, no comments
        ]:

            # context
            print()
            print("//////////////////////////////////////////////////////////")
            print(f"using comments: {val}")
            print("//////////////////////////////////////////////////////////")

            with self.subTest(val=val):
                cnpot.main(_P_DIR_PRJ, [], [], "cp", "ver", "bugs", val)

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
            Path("src"),  # dir, warn, None
            Path("src/gui/desktop/template.desktop"),  # good
            (
                Path.home()
                / "Documents/Projects/Python/CNPot/tests/MyProject/"
                "src/gui/desktop/template.desktop"
            ),  # good
            Path("src/gui/gui.ui"),  # wrong type
        ]:

            # context
            print()
            print("//////////////////////////////////////////////////////////")
            print(f"using desk_in: {val}")
            print("//////////////////////////////////////////////////////////")

            with self.subTest(val=val):
                cnpot.main(_P_DIR_PRJ, [], [], "cp", "ver", "bugs", None, val)

    # --------------------------------------------------------------------------
    # Test the desk_out parameter
    # --------------------------------------------------------------------------
    def test_desk_out(self):
        """
        Test the desk_out parameter
        """

        # desk_out
        for val in [
            None,  # ignore
            Path("src"),  # is dir, fail
            Path.home() / "Documents/CNPot.desktop",  # abs ok
            Path("src/gui/desktop/CNPot.desktop"),  # rel ok
            Path("src/gui/desktop/CNPot.ui"),  # wrong type
        ]:

            # context
            print()
            print("//////////////////////////////////////////////////////////")
            print(f"using desk_out: {val}")
            print("//////////////////////////////////////////////////////////")

            with self.subTest(val=val):
                cnpot.main(
                    _P_DIR_PRJ, [], [], "cp", "ver", "bugs", None, None, val
                )

    # --------------------------------------------------------------------------
    # Test both desk_in and desk_out against each other
    # --------------------------------------------------------------------------
    def test_desk_xor(self):
        """
        Test both desk_in and desk_out against each other
        """

        # --------------------------------------------------------------------------
        # test each input against good/bad output

        # good desk_out
        d_out_good = Path("src/gui/desktop/CNPot.desktop")
        # bad desk_out
        d_out_bad = None

        # desk_in
        for val in [None, Path("src/gui/desktop/template.desktop")]:

            with self.subTest(val=val):

                # context
                print()
                print("//////////////////////////////////////////////////////")
                print(f"using desk_in: {val}")
                print(f"using desk_out: {d_out_good}")
                print("//////////////////////////////////////////////////////")

                # do it
                cnpot.main(
                    _P_DIR_PRJ,
                    [],
                    [],
                    "cp",
                    "ver",
                    "bugs",
                    None,
                    val,
                    d_out_good,
                )

                # context
                print()
                print("//////////////////////////////////////////////////////")
                print(f"using desk_in: {val}")
                print(f"using desk_out: {d_out_bad}")
                print("//////////////////////////////////////////////////////")

                # do it
                cnpot.main(
                    _P_DIR_PRJ,
                    [],
                    [],
                    "cp",
                    "ver",
                    "bugs",
                    None,
                    val,
                    d_out_bad,
                )


# ------------------------------------------------------------------------------
# Code to run when called from command line
# ------------------------------------------------------------------------------
if __name__ == "__main__":

    # run  the main function
    unittest.main()

# -)
