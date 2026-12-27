# ------------------------------------------------------------------------------
# Package : CNPot                                                  /          \
# Filename: cnpot.py                                              |     ()     |
# Date    : 12/10/2026                                            |            |
# Author  : cyclopticnerve                                        |   \____/   |
# License : WTFPLv2                                                \          /
# ------------------------------------------------------------------------------

"""
Like Babel, but terrible! (c)(r)(sm)(tm)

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
3: Create human language files, if they do not already exist
4: Update all human language files, if any source code has changed
5: < Translate > (no my yob)
6: Compile human-readable files to T-1000 files
7: Make a .desktop file if we need one (GOO-E)

The main function is also non-destructive, so you can run it repeatedly without
affecting existing files.

All of this is done in a single, top-level function.

That being said, it is dumb. VERY VERY DUMB!!!
It doesn't have any filters for inclusion/exclusion, so the best way to use it
is to set project_dir to you project folder, and add your source folder or
files to sources.
If it can't find something (other than project_dir), it will warn you but it
will keep trying each step using default values.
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

# file exts
_L_CLANG_EXTS: Final[list[str]] = [".py", ".glade", ".ui"]

# regex stuff
_R_CHARSET_SCH: Final[str] = (
    r"^(\"Content-Type: text/plain; charset=)(CHARSET)(\\n\")$"
)
_R_CHARSET_REP: Final[str] = r"\g<1>{}\g<3>"
_R_CHARSET_FLAGS: Final[re.RegexFlag] = re.M

# commands
_S_CMD_EXTRACT: Final[str] = (
    "xgettext "
    '--directory="{}" '
    '--output="{}" '
    # TODO: always use (and document)
    "--keyword=_p:1,2 "
    "--sort-by-file "
    "--copyright-holder={} "
    "--package-name={} "
    "--package-version={} "
    "--msgid-bugs-address={} "
    "{}"  # comments possibly, or empty string
)
_S_CMD_INIT: Final[str] = 'msginit -i "{}" -o "{}" -l {} --no-translator'
_S_CMD_UPDATE: Final[str] = (
    "msgmerge "
    "--update "
    "--previous "
    "--backup=none "
    "--sort-by-file "
    '"{}" '
    '"{}"'
)
_S_CMD_FMT: Final[str] = 'msgfmt -o "{}" "{}"'
_S_CMD_DESK: Final[str] = 'msgfmt --desktop -d "{}" --template="{}" -o "{}"'


# ------------------------------------------------------------------------------
# Public functions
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
            absolute, it must be a directory, and it must exist.
        sources: A list of Paths to search for source files. These items can be
            relative to project_dir, or absolute. They can also be folders or
            files. If this list is empty, scan all of **project_dir**.
        langs: A list of language codes to use for translations. To add a new
            translation language, add it to this list. This list is only used
            to add new translation files, all existing files will always be
            updated/compiled.
        copyright_holder: The name to use in the header of .pot/.po files.
        version: The project's version number, as a string.
        bugs: An email address or website to report translation bugs.
        comments: A string to mark comments as relevant to a translation. This
            can be a value of None (no comments), "" (all comments), or a
            string to search for in the comments. (default: None)
        desk_in: The Path to the template .desktop file. (default: None)
        desk_out: The Path to the translated .desktop file. This file is
            created if it does not exist, and overwritten if it does. (default:
            None)

    Raises:
        IOError: If project_dir is not absolute, is not a directory, or does
            not exist.

    This function does all the work to scrape strings from the source code,
    produce a PO Template, and compile translated .po files into .mo files.
    Nine out of ten times you run this function, the only thing that changes is
    the version number (and sometimes a new language). You can call this
    function from another function that only takes those two parameters, and
    uses fixed values for all the others.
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
        raise IOError(_S_ERR_PRJ_DIR.format(project_dir))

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

        if src.is_file() and not src.suffix.lower() in _L_CLANG_EXTS:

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
    sources_out: list[Path] = []

    # for each item in sources
    for src in sources:

        # if src is dir
        if src.is_dir():

            # for each extension
            for ext in _L_CLANG_EXTS:

                # get matching files and add to list
                glob_str = _S_GLOB_EXT.format(ext)
                glob_res = list(src.glob(glob_str, case_sensitive=False))

                # update result lang's val
                sources_out.extend(glob_res)

        # if src is file
        elif src.is_file():

            # update result lang's val
            sources_out.append(src)

            # # check ext
            # if src.suffix.lower() in _L_CLANG_EXTS:

            #     # update result lang's val
            #     sources_out.append(src)
            # else:
            #     # warn but do not add
            #     print(_S_WARN_SRC_INVALID.format(src))

    # scrub project_dir
    sources_out = [
        (
            src.relative_to(project_dir)
            if src.is_relative_to(project_dir)
            else src
        )
        for src in sources_out
    ]

    # remove duplicate Paths from res list
    # "once again, for the second time!" - AvE
    sources_out = list(set(sources_out))

    # point old var to new list
    sources = sources_out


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

    # Nothing to do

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

    # get file structure
    p_i18n_dir = project_dir / _S_DIR_I18N
    p_locales_dir = p_i18n_dir / _S_DIR_LOCALES
    p_po_dir = p_i18n_dir / _S_DIR_PO

    # make dir structure
    p_i18n_dir.mkdir(exist_ok=True)
    p_locales_dir.mkdir(exist_ok=True)
    p_po_dir.mkdir(exist_ok=True)

    # --------------------------------------------------------------------------
    # Get pot file (required for steps 2, 3, 4)
    # --------------------------------------------------------------------------

    # this is used a lot (steps 2, 3, 4)
    p_pot_file = p_i18n_dir / _S_FILE_POT.format(project_dir.name)

    # --------------------------------------------------------------------------
    # NB: step 1 is source code
    # --------------------------------------------------------------------------

    # --------------------------------------------------------------------------
    # 2. extract (run xgettext to produce a .pot file)
    # --------------------------------------------------------------------------

    # format cmd
    cmd = _S_CMD_EXTRACT.format(
        str(project_dir),
        str(p_pot_file),
        copyright_holder,
        project_dir.name,
        version,
        bugs,
        comments,
    )

    # --------------------------------------------------------------------------

    # make source list into strings and quote them
    s_sources = [f"'{str(src)}'" for src in sources]

    # make a string list
    cmd += " ".join(s_sources)

    # run cmd
    cmd = shlex.split(cmd)
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(e)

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
    # TODO: this can be done by adding '.UTF-8' to the lang code

    # fix charset in pot
    if p_pot_file.exists():
        text = p_pot_file.read_text()
        text = re.sub(
            _R_CHARSET_SCH,
            _R_CHARSET_REP.format(_S_ENCODING),
            text,
            flags=_R_CHARSET_FLAGS,
        )
        p_pot_file.write_text(text)

    # --------------------------------------------------------------------------
    # 3. init (create po files)
    # --------------------------------------------------------------------------

    # NB: removing a lang from langs will not remove old po/mo files

    # for each lang
    for lang in langs:

        # get path to lang po
        p_file_po = p_po_dir / _S_FILE_PO.format(lang)

        # ignore existing files (wait for update)
        if p_file_po.exists():
            continue

        # get cmd
        cmd = _S_CMD_INIT.format(
            str(p_pot_file),
            str(p_file_po),
            lang,
        )

        # run cmd
        cmd = shlex.split(cmd)
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            print(e)

    # --------------------------------------------------------------------------
    # Get all po files (required for steps 4, 6, 7)
    # --------------------------------------------------------------------------

    # NB: must be done AFTER init, in case we added a new lang
    l_path_pos = list(p_po_dir.glob(_S_GLOB_PO, case_sensitive=False))

    # --------------------------------------------------------------------------
    # 4. update
    # --------------------------------------------------------------------------

    # run update for each file separately
    for p_file_po in l_path_pos:

        # get cmd
        cmd = _S_CMD_UPDATE.format(str(p_file_po), str(p_pot_file))

        # run cmd
        cmd = shlex.split(cmd)
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            print(e)

    # --------------------------------------------------------------------------
    # NB: step #5 is translate
    # --------------------------------------------------------------------------

    # Nothing to do

    # --------------------------------------------------------------------------
    # 6. Compile
    # --------------------------------------------------------------------------

    # the mo file format (<project_dir.name>.mo)
    p_mo_file = _S_FILE_MO.format(project_dir.name)

    # run update for each file separately
    for p_file_po in l_path_pos:

        # get output location
        p_dir_mo = p_locales_dir / _S_DIR_MO.format(p_file_po.stem)
        p_dir_mo.mkdir(parents=True, exist_ok=True)
        p_file_mo = p_dir_mo / p_mo_file

        # get cmd
        cmd = _S_CMD_FMT.format(str(p_file_mo), str(p_file_po))

        # run cmd
        cmd = shlex.split(cmd)
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            print(e)

    # ----------------------------------------------------------------------
    # 7. Desktop
    # ----------------------------------------------------------------------

    # get location of linguas file
    p_linguas_file = p_po_dir / _S_FILE_LINGUAS

    # check if we want to do this
    if desk_in and desk_out:

        # write the LINGUAS file by getting get all files in po dir
        # NB: this is the only file we create ourselves, and the only one we
        # edit besides the charset in the .pot file
        l_po_lang = [p_file_po.stem for p_file_po in l_path_pos]
        s_linguas = " ".join(l_po_lang)
        p_linguas_file.write_text(s_linguas)

        # get cmd
        cmd = _S_CMD_DESK.format(str(p_po_dir), str(desk_in), str(desk_out))

        # run cmd
        cmd = shlex.split(cmd)
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            print(e)

    # DEBUG: print everything for tests
    # NB: i dont know how to join literals and f strings without using +=
    # may Bob and FSM forgive me
    s = "\n"
    s += "******************************************************************\n"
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
    s += "******************************************************************\n"

    # all done
    print(s)


# -)
