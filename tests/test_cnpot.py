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
of parameters, and y is the number of possible values. So we do them one at a
time, to keep my laptop from fucking off into low earth orbit. -)
"""

# ------------------------------------------------------------------------------
# Imports
# ------------------------------------------------------------------------------

# system imports
from pathlib import Path
import shutil
import unittest

# local imports
from cnpot import cnpot

# ------------------------------------------------------------------------------
# Constants
# ------------------------------------------------------------------------------

# This is the only project_dir that is valid
# use it for all following tests (except test_project_dir)
_P_DIR_PRJ = Path(__file__).parents[1].resolve() / "tests/MyProject"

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
        Test the project_dir parameter.
        """

        # project_dir
        for val in [
            #
            # oblig
            None,
            #
            # funky Paths
            # NB: THESE ARE ALWAYS PASSED AS "." or ".." (RELATIVE)
            # CNPOT WILL RESOLVE THEM TO PROJECT_DIR, NOT THIS SCRIPT'S CWD
            Path(),
            Path(""),
            Path("."),
            Path(".."),
            #
            # good Paths
            Path("tests/MyProject/src"),  # relative
            # NB: this is the only one that should work
            _P_DIR_PRJ,  # absolute
            #
            # bad Paths
            Path("myproject.json"),  # relative
            _P_DIR_PRJ / "foo",  # absolute
        ]:

            # context
            print()
            print("//////////////////////////////////////////////////////////")
            print(f"using project_dir: {val}")
            print("//////////////////////////////////////////////////////////")

            # run with params
            with self.subTest(val=val):
                try:
                    cnpot.main(val, [], [], "cp", "ver", "bugs")
                except ValueError as e:
                    print(e)  # project_dir
                except OSError as e:
                    print(e)  # subprocess

    # --------------------------------------------------------------------------
    # Test the sources parameter
    # --------------------------------------------------------------------------
    def test_sources(self):
        """
        Test the sources parameter

        When we run this test or those that follow, it should always assume
        **project_dir** has been fixed. We already have the path to the project
        from the global above. If that folder has any folders you don't want to
        scan, such as a venv, you have to put your source files in a subfolder
        and set the path to that subfolder here.
        """

        # sources
        for val in [
            #
            # oblig
            None,  # [project_dir]
            #
            # the emptiness
            [],  # [project_dir]
            #
            # good dir Paths
            [Path("")],  # rel, [project_dir]
            [Path("src")],  # relative
            [_P_DIR_PRJ / "src"],  # absolute
            #
            # bad dir Paths
            [Path("foo")],  # relative
            [_P_DIR_PRJ / "foo"],  # absolute
            #
            # good file Paths
            [Path("../__init__.py")],  # relative
            [_P_DIR_PRJ.parent / "__init__.py"],  # absolute
            #
            # bad file Paths
            [Path("../tests/foo.bar")],  # relative
            [_P_DIR_PRJ / "foo.bar"],  # absolute
            #
            # invalid file Paths (exist but not in exts)
            [Path("foo.bar")],  # relative
            [_P_DIR_PRJ / "foo.bar"],  # absolute
        ]:

            # context
            print()
            print("//////////////////////////////////////////////////////////")
            print(f"using sources: {val}")
            print("//////////////////////////////////////////////////////////")

            # run with params
            with self.subTest(val=val):
                try:
                    cnpot.main(_P_DIR_PRJ, val, [], "cp", "ver", "bugs")
                except ValueError as e:
                    print(e)  # project_dir
                except OSError as e:
                    print(e)  # subprocess

    # --------------------------------------------------------------------------
    # Test the langs parameter
    # --------------------------------------------------------------------------
    def test_langs(self):
        """
        Test the langs parameter.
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
                try:
                    cnpot.main(_P_DIR_PRJ, [], val, "cp", "ver", "bugs")
                except ValueError as e:
                    print(e)  # project_dir
                except OSError as e:
                    print(e)  # subprocess

    # --------------------------------------------------------------------------
    # Test the comments parameter
    # --------------------------------------------------------------------------
    def test_comments(self):
        """
        Test the comments parameter.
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

            # run with params
            with self.subTest(val=val):
                try:
                    cnpot.main(_P_DIR_PRJ, [], [], "cp", "ver", "bugs", val)
                except ValueError as e:
                    print(e)  # project_dir
                except OSError as e:
                    print(e)  # subprocess

    # --------------------------------------------------------------------------
    # Test the desk_in parameter
    # --------------------------------------------------------------------------
    # @unittest.skipIf(not _B_TEST_DESK_IN, "skipping desk_in test")
    def test_desk_in(self):
        """
        Test the desk_in parameter.
        """

        # desk_in
        for val in [
            None,  # ignore
            Path("src"),  # dir, warn, None
            Path("src/gui/desktop/template.desktop"),  # rel ok
            _P_DIR_PRJ / "src/gui/desktop/template.desktop",  # abs ok
            Path("src/gui/gui.ui"),  # wrong type
        ]:

            # context
            print()
            print("//////////////////////////////////////////////////////////")
            print(f"using desk_in: {val}")
            print("//////////////////////////////////////////////////////////")

            # run with params
            with self.subTest(val=val):
                try:
                    cnpot.main(
                        _P_DIR_PRJ, [], [], "cp", "ver", "bugs", None, val
                    )
                except ValueError as e:
                    print(e)  # project_dir
                except OSError as e:
                    print(e)  # subprocess

    # --------------------------------------------------------------------------
    # Test the desk_out parameter
    # --------------------------------------------------------------------------
    def test_desk_out(self):
        """
        Test the desk_out parameter.
        """

        # desk_out
        for val in [
            None,  # ignore
            Path("src"),  # dir, warn, None
            Path("src/gui/desktop/MyProject.desktop"),  # rel ok
            _P_DIR_PRJ / "tests/MyProject.desktop",  # abs ok
            Path("src/gui/desktop/MyProject.ui"),  # wrong type
        ]:

            # context
            print()
            print("//////////////////////////////////////////////////////////")
            print(f"using desk_out: {val}")
            print("//////////////////////////////////////////////////////////")

            # run with params
            with self.subTest(val=val):
                try:
                    cnpot.main(
                        _P_DIR_PRJ,
                        [],
                        [],
                        "cp",
                        "ver",
                        "bugs",
                        None,
                        None,
                        val,
                    )
                except ValueError as e:
                    print(e)  # project_dir
                except OSError as e:
                    print(e)  # subprocess

    # --------------------------------------------------------------------------
    # Test both desk_in and desk_out against each other
    # --------------------------------------------------------------------------
    def test_desk_xor(self):
        """
        Test both desk_in and desk_out against each other.
        """

        # ----------------------------------------------------------------------
        # test each input against good/bad output

        # good desk_out
        p_out_good = Path("src/gui/desktop/MyProject.desktop")

        # bad desk_out
        p_out_bad = None

        # desk_in good/bad
        for val in [Path("src/gui/desktop/template.desktop"), None]:

            # run with params
            with self.subTest(val=val):

                # context
                print()
                print("//////////////////////////////////////////////////////")
                print(f"using desk_in: {val}")
                print(f"using desk_out: {p_out_good}")
                print("//////////////////////////////////////////////////////")

                # do either 1/1 or 0/1
                try:
                    cnpot.main(
                        _P_DIR_PRJ,
                        [],
                        [],
                        "cp",
                        "ver",
                        "bugs",
                        None,
                        val,
                        p_out_good,
                    )
                except ValueError as e:
                    print(e)  # project_dir
                except OSError as e:
                    print(e)  # subprocess

                # context
                print()
                print("//////////////////////////////////////////////////////")
                print(f"using desk_in: {val}")
                print(f"using desk_out: {p_out_bad}")
                print("//////////////////////////////////////////////////////")

                # do either 1/0 or 0/0
                try:
                    cnpot.main(
                        _P_DIR_PRJ,
                        [],
                        [],
                        "cp",
                        "ver",
                        "bugs",
                        None,
                        val,
                        p_out_bad,
                    )
                except ValueError as e:
                    print(e)  # project_dir
                except OSError as e:
                    print(e)  # subprocess

    # --------------------------------------------------------------------------
    # Test the main function with sensible inputs (first run)
    # --------------------------------------------------------------------------
    def test_first(self):
        """
        Test the main function with sensible inputs (first run).
        """

        # context
        print()
        print("//////////////////////////////////////////////////////////")
        print("using sensible inputs (first run)")
        print("//////////////////////////////////////////////////////////")

        # nuke old folder
        p_dir_i18n = _P_DIR_PRJ / "i18n"
        if p_dir_i18n.exists():
            print("removing existing dir")
            shutil.rmtree(p_dir_i18n)

        # run with params
        try:
            cnpot.main(
                _P_DIR_PRJ,
                [Path("src")],
                ["es"],
                "cyclopticnerve@gmail.com",
                "",
                "bugs.cyclopticnerve@gmail.com",
                "I18N",
                Path("src/gui/desktop/template.desktop"),
                Path("src/gui/desktop/MyProject.desktop"),
            )
        except ValueError as e:
            print(e)  # project_dir
        except OSError as e:
            print("xx:", e)  # subprocess

    # --------------------------------------------------------------------------
    # Test the main function with sensible inputs (next run)
    # --------------------------------------------------------------------------
    def test_next(self):
        """
        Test the main function with sensible inputs (next run).

        Generally the only values that change between runs is langs and
        version. You would also run it if an existing translation file changes,
        or source code changes are made.
        """

        # context
        print()
        print("//////////////////////////////////////////////////////////")
        print("using sensible inputs (next run)")
        print("//////////////////////////////////////////////////////////")

        # run with params
        try:
            cnpot.main(
                _P_DIR_PRJ,
                [Path("src")],
                ["es", "de"],
                "cyclopticnerve@gmail.com",
                "3.3.3",
                "BUGS.cyclopticnerve@gmail.com",
                "I18N",
                Path("src/gui/desktop/template.desktop"),
                Path("src/gui/desktop/MyProject.desktop"),
            )
        except ValueError as e:
            print(e)  # project_dir
        except OSError as e:
            print(e)  # subprocess


# ------------------------------------------------------------------------------
# Code to run when called from command line
# ------------------------------------------------------------------------------
if __name__ == "__main__":

    # run the main function
    unittest.main()

# In ten years, there will be no sit-down restaurants in America.

# -)
