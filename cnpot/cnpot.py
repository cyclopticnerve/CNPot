# ------------------------------------------------------------------------------
# Package : CNPot                                                  /          \
# Filename: cnpot.py                                              |     ()     |
# Date    : 12/10/2026                                            |            |
# Author  : cyclopticnerve                                        |   \____/   |
# License : WTFPLv2                                                \          /
# ------------------------------------------------------------------------------

"""
Like [Babel](https://babel.pocoo.org/en/latest/
"https://babel.pocoo.org/en/latest/"), but terrible!

This is a (minimal?) implementation of all steps required for the
internationalization of your project. It handles .py, .glade, .ui, and .desktop
files. There are plenty of tutorials out there that explain how to write your
Python code to be i18n compliant, but very few on how to do ALL the other work.
This module does the ugly stuff.
Also, this module is only tested to work on Ubuntu Linux 26.04, so YMMV.

This module handles 5 out of the 7 steps needed to be i18n compliant. The steps
are:

1. < Write source code > (no my yob)
2. Extract translatable strings out of source code
3. Create human language files, if they do not already exist
4. Update all human language files, if any source code has changed
5. < Translate > (no my yob)
6. Compile human-readable (.po) files to computer (.mo) files
7. Make a .desktop file if we need one (GOO-e)

The main function is also non-destructive, so you can run it repeatedly without
affecting existing files.

All of this is done in a single, top-level function.

There aren't any filters for exclusion, so the best way to avoid scanning your
.venv folder every time, is to use it like this:
1. Set project_dir to you project folder.
2. Add sources:
    - If your source files are in a subdirectory, add that folder to sources.
    - If your files are in the top level, add them individually to sources.

If the function can't find something (other than project_dir), it will warn you
but it will keep trying each step using default values.
"""

# ------------------------------------------------------------------------------
# Imports
# ------------------------------------------------------------------------------

# system imports
from pathlib import Path
from pprint import pformat
import re
import shlex
import subprocess
from typing import Final

# ------------------------------------------------------------------------------
# Constants
# ------------------------------------------------------------------------------

# debug mode
_B_DEBUG = False

# fixed strings
_S_ENCODING: Final[str] = "UTF-8"
_S_GLOB_PO: Final[str] = "**/*.po"

# dir names
_S_DIR_I18N: Final[str] = "i18n"
_S_DIR_LOCALES: Final[str] = "locales"
_S_DIR_PO: Final[str] = "po"

# file names
_S_FILE_LINGUAS: Final[str] = "LINGUAS"

# file extensions
_S_EXT_DESK: Final[str] = ".desktop"

# format strings
_S_GLOB_EXT: Final[str] = "**/*{}"
_S_CMD_COMMENT: Final[str] = "-c{} "
_S_FILE_POT: Final[str] = "{}.pot"
_S_FILE_PO: Final[str] = "{}.po"
_S_FILE_MO: Final[str] = "{}.mo"
_S_DIR_MO: Final[str] = "{}/LC_MESSAGES"

# errors
_S_ERR_PRJ_DIR: Final[str] = (
    "Error: project_dir '{}' must be an absolute existing directory"
)
_S_ERR_XGT_FAIL: Final[str] = (
    "xgettext failed with cmd:\n{}\nand stderr was:\n{}"
)
_S_ERR_INT_FAIL: Final[str] = (
    "msginit failed with cmd:\n{}\nand stderr was:\n{}"
)
_S_ERR_UPD_FAIL: Final[str] = (
    "msgmerge failed with cmd:\n{}\nand stderr was:\n{}"
)
_S_ERR_FMT_FAIL: Final[str] = (
    "msgfmt failed with cmd:\n{}\nand stderr was:\n{}"
)

# warnings
_S_WARN_SRC_EXIST: Final[str] = "Warning: source '{}' does not exist"
_S_WARN_SRC_INVALID: Final[str] = "Warning: source '{}' is not a valid source"
_S_WARN_DESK_IN: Final[str] = (
    "Warning: desk_in '{}' does not exist or is not a desktop file"
)
_S_WARN_DESK_OUT: Final[str] = "Warning: desk_out '{}' is not a desktop file"
_S_WARN_NO_IN_YES_OUT: Final[str] = (
    "Warning: desk_in is not valid, but desk_out is valid"
)
_S_WARN_YES_IN_NO_OUT: Final[str] = (
    "Warning: desk_in is valid, but desk_out is not valid"
)

# commands
_S_CMD_EXTRACT: Final[str] = (
    "xgettext "
    "--directory='{}' "  # project_dir
    "--output='{}' "  # p_file_pot
    # NB: always use (and document)
    "--keyword=_p:1,2 "
    "--sort-by-file "
    "--copyright-holder={} "  # copyright_holder
    "--package-name={} "  # project_dir.name
    "--package-version={} "  # version
    "--msgid-bugs-address={} "  # bugs
    "{}"  # comments possibly, or empty string
)
# NB: format params are p_file_pot, p_file_po, lang
_S_CMD_INIT: Final[str] = (
    "msginit "
    "-i "
    "'{}' "  # p_file_pot
    "-o "
    "'{}' "  # p_file_po
    "-l "
    "{} "  # lang
    "--no-translator"
)
_S_CMD_UPDATE: Final[str] = (
    "msgmerge "
    "--update "
    "--previous "
    "--backup=none "
    "--sort-by-file "
    "'{}' "  # p_file_po
    "'{}'"  # p_file_pot
)
_S_CMD_FMT: Final[str] = (
    "msgfmt "
    "-o "
    "'{}' "  # p_file_mo
    "'{}'"  # p_file_po
)
_S_CMD_DESK: Final[str] = (
    "msgfmt "
    "--desktop "
    "-d "
    "'{}' "  # p_dir_po
    "--template='{}' "  # desk_in
    "-o "
    "'{}'"  # desk_out
)

# file exts
L_EXT_CLANGS: Final[list[str]] = [".py", ".glade", ".ui"]

# regex stuff
_R_CHARSET_SCH: Final[str] = (
    r"^(\"Content-Type: text/plain; charset=)(CHARSET)(\\n\")$"
)
_R_CHARSET_REP: Final[str] = r"\g<1>{}\g<3>"
_R_CHARSET_FLAGS: Final[re.RegexFlag] = re.M
_R_VERSION_SCH: Final[str] = r"^(\"Project-Id-Version: )(.* )(.*)(\\n\")$"
_R_VERSION_REP: Final[str] = r"\g<1>\g<2>{}\g<4>"
_R_VERSION_FLAGS: Final[re.RegexFlag] = re.M

# ------------------------------------------------------------------------------
# Public functions
# ------------------------------------------------------------------------------


# ------------------------------------------------------------------------------
# Do all the steps to make i18n
# ------------------------------------------------------------------------------
def main(
    #
    # input
    project_dir: Path,
    sources: list[Path],
    #
    # output
    langs: list[str],
    #
    # meta
    # NB: "copyright" is a Python builtin
    copyright_holder: str,
    version: str,
    bugs: str,
    #
    # comments
    comments: str | None = None,
    #
    # desktop
    # NB: these are rarely used, we usually ignore them
    desk_in: Path | None = None,
    desk_out: Path | None = None,
):
    """
    Do all the steps to make i18n.

    Args:
        project_dir: The Path to the project directory. This Path must be
            absolute, it must exist, and it must be a directory.
        sources: A list of Paths to search for source files. These items can be
            relative to project_dir, or absolute. They can also be folders or
            files. If this list is empty, scan all of **project_dir**.
        langs: A list of language codes to use for translations. To add a new
            translation language, add it to this list. This list is only used
            to add new translation files. All existing files will always be
            updated/compiled, and no files will be removed.
        copyright_holder: The name to use in the header of .pot/.po files.
        version: The project's version number, as a string.
        bugs: An email address or website to report translation bugs.
        comments: A string to mark comments as relevant to a translation. This
            can be a value of None (no comments), "" (all comments), or a
            string to search for in the comments. Only applies to Python files.
            (default: None)
        desk_in: The Path to the template .desktop file. (default: None)
        desk_out: The Path to the translated .desktop file. This file is
            created if it does not exist, and overwritten if it does.
            (default: None)

    Raises:
        ValueError: If project_dir is not absolute, does not exist, or is not a
            directory.
        OSError: If any of the subprocesses fails.

    This function does all the work to scrape strings from the source code,
    produce a PO Template, and compile translated .po files into .mo files.
    You should run this function when:
    - The source code has changed (strings were added/edited/removed).
    - An existing .po file has updated translations.
    - A source file has been created/deleted (make sure sources is updated).
    - The version number has changed.
    - A new language has been added.

    """

    # --------------------------------------------------------------------------
    # sanitize project_dir
    # --------------------------------------------------------------------------

    # test if dir and exists
    if (
        not project_dir
        or not project_dir.is_absolute()
        or not project_dir.is_dir()  # also exists()
    ):
        raise ValueError(_S_ERR_PRJ_DIR.format(project_dir))

    # --------------------------------------------------------------------------
    # sanitize sources
    # --------------------------------------------------------------------------

    # test for none or empty, default to project_dir
    if not sources:
        sources = [project_dir]

    # make each source absolute against project_dir
    sources = [
        src if src.is_absolute() else project_dir / src for src in sources
    ]

    # get rid of duplicates
    sources = list(set(sources))

    # check that all sources exist
    for src in sources:

        # if src not exist
        if not src.exists():

            # pop and warn
            sources.remove(src)
            print(_S_WARN_SRC_EXIST.format(src))

        # NB: fall through for non-existent files, but is_file() will fail
        if src.is_file() and not src.suffix.lower() in L_EXT_CLANGS:

            # pop and warn
            sources.remove(src)
            print(_S_WARN_SRC_INVALID.format(src))

    # empty list gives no input if sources is once again empty
    # (i.e. popped all non existent)
    # NB gotta give xgettext something
    if not sources:
        sources = [project_dir]

    # --------------------------------------------------------------------------
    # we now have a bare minimum set of clean sources

    # save Path results here
    l_path_sources: list[Path] = []

    # for each item in sources
    for src in sources:

        # if src is dir
        if src.is_dir():

            # for each extension
            for ext in L_EXT_CLANGS:

                # get matching files and add to list
                s_glob_sch = _S_GLOB_EXT.format(ext)
                s_glob_res = list(src.glob(s_glob_sch, case_sensitive=False))

                # update result lang's val
                l_path_sources.extend(s_glob_res)

        # if src is file
        elif src.is_file():

            # update result lang's val
            l_path_sources.append(src)

    # scrub project_dir
    # NB: this gives us shorter path names for cmd and locations in .pot/.po
    l_path_sources = [
        (
            src.relative_to(project_dir)
            if src.is_relative_to(project_dir)
            else src
        )
        for src in l_path_sources
    ]

    # remove duplicate Paths from res list
    # "once again, for the second time!" - AvE
    l_path_sources = list(set(l_path_sources))

    # point old var to new list
    sources = l_path_sources

    # --------------------------------------------------------------------------
    # sanitize langs
    # --------------------------------------------------------------------------

    # strip empty strings
    if not langs:
        langs = []
    langs = [lang for lang in langs if lang]

    # --------------------------------------------------------------------------
    # sanitize meta
    # --------------------------------------------------------------------------

    # nothing to do

    # --------------------------------------------------------------------------
    # sanitize comments
    # --------------------------------------------------------------------------

    # --------------------------------------------------------------------------
    # there are three possible options for comments in xgettext:
    # 1. if '-c' is not present, ignore all comments (comments = None)
    # 2. if only '-c' is present, show all comments (comments = "")
    # 3. if '-cCOMMENT' is present, show only lines after first occurrence of
    #    'COMMENT'

    # NB: comments are considered all lines before a translatable string that
    # start with '#', or empty lines. empty lines do not appear in the output.
    # when '-c' is used, parsing stops when the earliest non-empty, non-comment
    # line is found. when using '-cCOMMENT', parsing stops when the earliest
    # occurrence of "COMMENT" is found, or a non-empty, non-comment line is
    # found.
    # --------------------------------------------------------------------------

    # add comment tag or ignore
    # NB: explicit check against None, since we need to know about empty string
    if comments is None:
        comments = ""
    else:
        comments = _S_CMD_COMMENT.format(comments)

    # --------------------------------------------------------------------------
    # sanitize desk_in/desk_out
    # --------------------------------------------------------------------------

    # fix desk_in
    if desk_in:

        # make abs Path
        if not desk_in.is_absolute():
            desk_in = project_dir / desk_in

        # if not exist or not file or not correct ext
        if not desk_in.is_file() or not desk_in.suffix.lower() == _S_EXT_DESK:

            # warn and make none
            print(_S_WARN_DESK_IN.format(desk_in))
            desk_in = None

    # fix desk out
    if desk_out:

        # make abs Path
        if not desk_out.is_absolute():
            desk_out = project_dir / desk_out

        # if not correct ext
        if not desk_out.suffix.lower() == _S_EXT_DESK:

            # warn and make none
            print(_S_WARN_DESK_OUT.format(desk_out))
            desk_out = None

    # we need both or neither
    if not desk_in and desk_out:
        print(_S_WARN_NO_IN_YES_OUT)
    elif desk_in and not desk_out:
        print(_S_WARN_YES_IN_NO_OUT)

    # --------------------------------------------------------------------------
    # filesystem housekeeping
    # --------------------------------------------------------------------------

    # get dir structure
    p_dir_i18n = project_dir / _S_DIR_I18N
    p_dir_locales = p_dir_i18n / _S_DIR_LOCALES
    p_dir_po = p_dir_i18n / _S_DIR_PO

    # make dir structure
    p_dir_i18n.mkdir(exist_ok=True)
    p_dir_locales.mkdir(parents=True, exist_ok=True)
    p_dir_po.mkdir(parents=True, exist_ok=True)

    # --------------------------------------------------------------------------
    # Get pot file (required for steps 2, 3, 4)
    # --------------------------------------------------------------------------

    # this is used a lot (steps 2, 3, 4)
    p_file_pot = p_dir_i18n / _S_FILE_POT.format(project_dir.name)

    # --------------------------------------------------------------------------
    # NB: step 1 is source code
    # --------------------------------------------------------------------------

    # nothing to do

    # --------------------------------------------------------------------------
    # 2. extract (run xgettext to produce a .pot file)
    # --------------------------------------------------------------------------

    # format cmd
    cmd = _S_CMD_EXTRACT.format(
        str(project_dir),
        str(p_file_pot),
        copyright_holder,
        project_dir.name,
        version,
        bugs,
        comments,
    )

    # make source list into strings and quote them
    s_sources = [f"'{str(src)}'" for src in sources]

    # make a string list
    cmd += " ".join(s_sources)

    # run cmd
    cmd = shlex.split(cmd)
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        msg = _S_ERR_XGT_FAIL.format(e.cmd, e.stderr)
        raise OSError(msg) from e

    # --------------------------------------------------------------------------

    # NB: this is one thing i dont like about xgettext/msginit.
    # when you run xgettext, the pot file's charset is 'CHARSET', which is a
    # placeholder for msginit.
    # then when you run msginit, if it finds that placeholder, it changes it to
    # 'ASCII' in the po file.
    # we want 'UTF-8', but there is no option for this in msginit.
    # a good po editor should do this automatically, but (gasp!) some people
    # edit files with a text editor.
    # the easiest way to fix this is just set the charset to 'UTF-8' in the pot
    # file.

    # fix charset in pot using a simple sub
    if p_file_pot.exists():
        s_text = p_file_pot.read_text()
        s_text = re.sub(
            _R_CHARSET_SCH,
            _R_CHARSET_REP.format(_S_ENCODING),
            s_text,
            flags=_R_CHARSET_FLAGS,
        )
        p_file_pot.write_text(s_text)

    # --------------------------------------------------------------------------
    # 3. init (create po files)
    # --------------------------------------------------------------------------

    # NB: removing a lang from langs will not remove old po/mo files

    # for each lang
    for lang in langs:

        # get path to lang po
        p_file_po = p_dir_po / _S_FILE_PO.format(lang)

        # ignore existing files (wait for update)
        if p_file_po.exists():
            continue

        # format cmd
        cmd = _S_CMD_INIT.format(str(p_file_pot), str(p_file_po), lang)

        # run cmd
        cmd = shlex.split(cmd)
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            msg = _S_ERR_INT_FAIL.format(e.cmd, e.stderr)
            raise OSError(msg) from e

    # --------------------------------------------------------------------------
    # Get all po files (required for steps 4, 6, 7)
    # --------------------------------------------------------------------------

    # NB: must be done AFTER init, in case we added a new lang
    l_path_pos = list(p_dir_po.glob(_S_GLOB_PO, case_sensitive=False))

    # --------------------------------------------------------------------------
    # 4. update
    # --------------------------------------------------------------------------

    # run update for each file separately
    for p_file_po in l_path_pos:

        # format cmd
        cmd = _S_CMD_UPDATE.format(str(p_file_po), str(p_file_pot))

        # run cmd
        cmd = shlex.split(cmd)
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            msg = _S_ERR_UPD_FAIL.format(e.cmd, e.stderr)
            raise OSError(msg) from e

        # ----------------------------------------------------------------------
        # NB: here is another issue. msgmerge does not update the product
        # version number in the po files. so we do it manually I GUESS!?!?
        # update version number
        s_text = p_file_po.read_text()
        s_text = re.sub(
            _R_VERSION_SCH,
            _R_VERSION_REP.format(version),
            s_text,
            flags=_R_VERSION_FLAGS,
        )
        p_file_po.write_text(s_text)

    # --------------------------------------------------------------------------
    # NB: step #5 is translate
    # --------------------------------------------------------------------------

    # nothing to do

    # --------------------------------------------------------------------------
    # 6. compile
    # --------------------------------------------------------------------------

    # the mo file format (<project_dir.name>.mo)
    p_file_mo = _S_FILE_MO.format(project_dir.name)

    # run update for each file separately
    for p_file_po in l_path_pos:

        # get output location
        p_dir_mo = p_dir_locales / _S_DIR_MO.format(p_file_po.stem)
        p_dir_mo.mkdir(parents=True, exist_ok=True)
        p_file_mo = p_dir_mo / p_file_mo

        # format cmd
        cmd = _S_CMD_FMT.format(str(p_file_mo), str(p_file_po))

        # run cmd
        cmd = shlex.split(cmd)
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            msg = _S_ERR_FMT_FAIL.format(e.cmd, e.stderr)
            raise OSError(msg) from e

    # ----------------------------------------------------------------------
    # 7. Desktop
    # ----------------------------------------------------------------------

    # get location of linguas file
    p_file_linguas = p_dir_po / _S_FILE_LINGUAS

    # check if we want to do this
    if desk_in and desk_out:

        # write the LINGUAS file by getting get all files in po dir
        # NB: this is the only file we create ourselves, and the only one we
        # edit besides the charset in the .pot file
        l_po_lang = [p_file_po.stem for p_file_po in l_path_pos]
        s_linguas = " ".join(l_po_lang)
        p_file_linguas.write_text(s_linguas)

        # format cmd
        cmd = _S_CMD_DESK.format(str(p_dir_po), str(desk_in), str(desk_out))

        # run cmd
        cmd = shlex.split(cmd)
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            msg = _S_ERR_FMT_FAIL.format(e.cmd, e.stderr)
            raise OSError(msg) from e

    # print everything for tests
    # NB: i dont know how to join literals and f strings without using +=
    # may Bob and FSM forgive me
    if _B_DEBUG:
        s = "\n"
        s += "**************************************************************\n"
        s += f"Project directory: {project_dir}\n"
        s += "Sources:\n"
        s += pformat(sources) + "\n"
        s += "Languages:\n"
        s += pformat(langs) + "\n"
        s += f"Copyright holder: {copyright_holder}\n"
        s += f"Version: {version}\n"
        s += f"Bugs: {bugs}\n"
        s += f"Comments: '{comments}'\n"
        s += f"Desktop input: {desk_in}\n"
        s += f"Desktop output: {desk_out}\n"
        s += "**************************************************************\n"
        print(s)


# This comment intentionally left blank.

# -)
