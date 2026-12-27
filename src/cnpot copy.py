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
Also, this module is only tested to work on Ubuntu Linux 26.04, so YMMV.

This module handles 5 out of the 7 steps needed to be i18n compliant. The steps
are:

1. < write source code > (no my yob)
-- sanitize all input --
2. extract translatable strings out of source code
3: create human language files, if they do not already exist
4: update all human language files, if any source code has changed
5: < translate > (no my yob)
6: compile human-readable files to T-1000 files
7: make a .desktop file if we need one (GOO-E)

The main function is also non-destructive, so you can run it repeatedly without
affecting existing files.

All of this is done in a single, top-level function.

That being said, it is dumb. VERY VERY DUMB!!!
It doesn't have any filters for inclusion/exclusion, or path hacks, so running
it from anything but your project's top folder is a VERY bad idea (ask me know
I know -)
"""

# ------------------------------------------------------------------------------
# Imports
# ------------------------------------------------------------------------------

# system imports
from pathlib import Path
from pprint import pformat
import re
import shlex
import subprocess as sp
from typing import Final, Sequence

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
_S_ERR_PRJ_DIR: Final[str] = "Error: project_dir '{}' must be an existing dir"

# warnings
_S_WARN_SRC: Final[str] = "Warning: source '{}' does not exist"
_S_WARN_DESK_IN: Final[str] = (
    "Warning: desk_in '{}' is not a desktop file or does not exist"
)
_S_WARN_DESK_OUT: Final[str] = "Warning: desk_out '{}' is not a desktop file"
_S_WARN_NO_IN_BUT_OUT: Final[str] = (
    "Warning: desk_in is not valid, but desk_out is valid"
)
_S_WARN_IN_BUT_NO_OUT: Final[str] = (
    "Warning: desk_in is valid, but desk_out is not valid"
)

# file exts for _do_glob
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
    # NB: always use (and document)
    "--keyword=_p:1,2 "
    "--sort-by-file "
    "--copyright-holder={} "
    "--package-name={} "
    "--package-version={} "
    "--msgid-bugs-address={} "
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
_S_CMD_DESK: Final[str] = 'msgfmt --desktop  --template="{}" -d "{}" -o "{}"'


# ------------------------------------------------------------------------------
# Public functions
# ------------------------------------------------------------------------------
def main(
    # ----------
    # input
    project_dir: Path | str | None = None,
    sources: Sequence[Path | str] | Path | str | None = None,
    # ----------
    # output
    langs: list[str] | None = None,
    # ----------
    # meta
    # NB: "copyright" is a Python builtin
    copyright_holder: str = "",
    version: str = "",
    bugs: str = "",
    comments: str | None = None,
    # ----------
    # desktop
    # NB: these are rarely used, we usually ignore them
    desk_in: Path | str | None = None,
    desk_out: Path | str | None = None,
):
    """
    Do all the steps to make i18n.

    Args:
        project_dir: The Path or string to the project directory, or None
            to use the current working directory. (default: None)
        sources: A list of Paths or strings to search for source files. These
            items can be relative to project_dir, or absolute. They can also be
            folders or files. (default: None)
        langs: A list of language codes to use for translations. To add a new
            translation language, add it to this list. (default: None)
        copyright_holder: The name to use in the header of .pot/.po files.
            (default: "")
        version: The project's version number. (default: "")
        bugs: An email address or website to report translation bugs. (default:
            "")
        tag: A string to mark comments are relevant to a translation. This can
            be a value of None (no comments), "" (all comments), or a string to
            search for in the comments. (default: None)
        desk_in: The Path to the template .desktop file. (default: None)
        desk_out: The Path to the translated .desktop file. (default: None)

    Raises:
        IOError: If project_dir is not a directory or does not exist

    This function does all the work to scrape strings from the source code,
    produce a PO Template, and compile translated .po files into .mo files.
    Also note that this function introduces a new shorthand function,
    '_p("singular", "plural", int)', that can be used as a shortcut for
    gettext.ngettext().
    """

    # DEBUG: print everything for tests
    # NB: i dont know how to join literals and f strings without using +=
    # may Bob and FSM forgive me
    s = "\n"
    s += "******************************************************************\n"
    s += "--- BEFORE SANITIZE ---\n"
    s += f"Project directory: {project_dir}\n"
    s += "Sources:\n"
    if sources:
        if isinstance(sources, Sequence):
            if len(sources) > 10:
                s += "    * TOO MANY SOURCES *\n"
            else:
                s += "    " + pformat(sources) + "\n"
        else:
            s += "    " + str(sources)
    else:
        s += "    None\n"
    s += "Languages:\n"
    s += "    " + pformat(langs) + "\n"
    s += f"Copyright holder: {copyright_holder}\n"
    s += f"Version: {version}\n"
    s += f"Bugs: {bugs}\n"
    s += f"Comments: {comments}\n"
    s += f"Desktop input: {desk_in}\n"
    s += f"Desktop output: {desk_out}\n"
    s += "******************************************************************\n"

    # all done
    print(s)

    # --------------------------------------------------------------------------
    # sanitize project_dir
    # --------------------------------------------------------------------------

    # assume cwd
    if not project_dir:
        project_dir = Path()

    # must be absolute (also str to Path)
    project_dir = Path(project_dir).resolve()

    # test if dir and exist
    if not project_dir.is_dir():  # also exists()
        raise IOError(_S_ERR_PRJ_DIR.format(project_dir))

    # --------------------------------------------------------------------------
    # sanitize sources
    # --------------------------------------------------------------------------

    # default source is project_dir (i.e. scan whole project_dir)
    # NB: this handles None and [], BUT NOT [""] (next check)
    if not sources:
        sources = [project_dir]

    # sanity check for single item (not list)
    if isinstance(sources, (Path, str)):
        sources = [sources]

    # remove all empty strings (BUT NOT empty Paths! empty Path is cwd)
    sources = [src for src in sources if src]

    # convert all items to paths
    # NB: don't use "sources" list, as this trips up the linter (looking
    # for list[Path | str])
    p_sources_in = [Path(src) for src in sources]

    # make each source absolute against start_dir
    p_sources_in = [
        src if src.is_absolute() else project_dir / src for src in p_sources_in
    ]

    # get rid of duplicates
    p_sources_in = list(set(p_sources_in))

    # check that all sources exist
    for src in p_sources_in:

        # if src not exist
        if not src.exists():

            # pop and warn
            p_sources_in.remove(src)
            print(_S_WARN_SRC.format(src))

    # else empty list gives no input if sources is once again empty (i.e
    # popped all non existent)
    if not p_sources_in:
        p_sources_in = [project_dir]

    # save Path results here
    p_sources_out: list[Path] = []

    # for each item in source_paths
    for src in p_sources_in:

        # src is dir
        if src.is_dir():

            # for each extension
            for ext in _L_CLANG_EXTS:

                # get matching files and add to list
                glob_str = _S_GLOB_EXT.format(ext)
                glob_res = list(src.glob(glob_str, case_sensitive=False))

                # update result lang's val
                p_sources_out.extend(glob_res)

        # src is file
        elif src.is_file():

            # check ext
            if src.suffix in _L_CLANG_EXTS:

                # update result lang's val
                p_sources_out.append(src)

    # scrub project_dir
    p_sources_out = [
        src.relative_to(project_dir)
        for src in p_sources_out
        if src.is_relative_to(project_dir)
    ]

    # point old var to new list
    sources = p_sources_out

    # remove duplicate strings from res list
    # "once again, for the second time!" - AvE
    sources = list(set(sources))

    # --------------------------------------------------------------------------
    # sanitize langs
    # --------------------------------------------------------------------------

    # default is just an empty list (do not call msginit)
    if not langs:
        langs = []

    # strip empty
    langs = [lang for lang in langs if lang]

    # --------------------------------------------------------------------------
    # sanitize meta
    # --------------------------------------------------------------------------

    # Nothing to do

    # --------------------------------------------------------------------------
    # sanitize comments
    # --------------------------------------------------------------------------

    # Nothing to do

    # --------------------------------------------------------------------------
    # sanitize desk_in/desk_out
    # --------------------------------------------------------------------------

    # fix desk_in
    if desk_in:

        # make abs Path
        desk_in = Path(desk_in)
        if not desk_in.is_absolute():
            desk_in = project_dir / desk_in

        # add desk_in or warn
        if (
            desk_in.is_file()  # also exists()
            and desk_in.suffix.lower() == _S_EXT_DESK
        ):

            # make rel to prj
            if desk_in.is_relative_to(project_dir):
                desk_in = desk_in.relative_to(project_dir)

            # add to sources
            p_sources_out.append(desk_in)
            p_sources_out = list(set(p_sources_out))
        else:
            # warn and make None
            print(_S_WARN_DESK_IN.format(desk_in))
            desk_in = None

    # fix desk out
    if desk_out:

        # make abs Path
        desk_out = Path(desk_out)
        if not desk_out.is_absolute():
            desk_out = project_dir / desk_out

            # warn if not file
            if desk_out.suffix.lower() == _S_EXT_DESK:

                # make rel to prj
                if desk_out.is_relative_to(project_dir):
                    desk_out = desk_out.relative_to(project_dir)
            else:
                # warn and make none
                print(_S_WARN_DESK_OUT.format(desk_out))
                desk_out = None

        # this is the orange part
        if not desk_in and desk_out:
            print(_S_WARN_NO_IN_BUT_OUT)
        elif desk_in and not desk_out:
            print(_S_WARN_IN_BUT_NO_OUT)

    # DEBUG: print everything for tests
    # NB: i dont know how to join literals and f strings without using +=
    # may Bob and FSM forgive me
    s = "\n"
    s += "******************************************************************\n"
    s += "--- AFTER SANITIZE ---\n"
    s += f"Project directory: {project_dir}\n"
    s += "Sources:\n"
    if sources:
        if len(sources) > 10:
            s += "    * TOO MANY SOURCES *\n"
        else:
            s += "    " + pformat(sources) + "\n"
    else:
        s += "    None\n"
    s += "Languages:\n"
    s += "    " + pformat(langs) + "\n"
    s += f"Copyright holder: {copyright_holder}\n"
    s += f"Version: {version}\n"
    s += f"Bugs: {bugs}\n"
    s += f"Comments: {comments}\n"
    s += f"Desktop input: {desk_in}\n"
    s += f"Desktop output: {desk_out}\n"
    s += "******************************************************************\n"

    # all done
    print(s)

    # --------------------------------------------------------------------------
    # filesystem housekeeping
    # --------------------------------------------------------------------------

    # get file structure
    _p_i18n_dir = project_dir / _S_DIR_I18N

    # get some dirs
    _p_locales_dir = _p_i18n_dir / _S_DIR_LOCALES
    _p_po_dir = _p_i18n_dir / _S_DIR_PO

    # get some internal variables
    _p_prj_name = project_dir.name
    _p_pot_file = _p_i18n_dir / _S_FILE_POT.format(_p_prj_name)
    _p_mo_file = _S_FILE_MO.format(_p_prj_name)
    _p_linguas_file = _p_po_dir / _S_FILE_LINGUAS

    # make dir structure
    _p_i18n_dir.mkdir(exist_ok=True)
    _p_po_dir.mkdir(exist_ok=True)
    _p_locales_dir.mkdir(exist_ok=True)

    # --------------------------------------------------------------------------
    # NB: step #1 is source code
    # --------------------------------------------------------------------------

    # --------------------------------------------------------------------------
    # 2. extract (run xgettext to produce a .pot file)
    # --------------------------------------------------------------------------

    # get cmd
    cmd = _S_CMD_EXTRACT.format(
        str(project_dir),
        str(_p_pot_file),
        copyright_holder,
        _p_prj_name,
        version,
        bugs,
    )

    # --------------------------------------------------------------------------
    # NB: why is -c separate?
    # there are three possible options for comments in xgettext:
    # 1. if '-c' is not present, ignore all comments (tag = None)
    # 2. if only '-c' is present, show all comments (tag = "")
    # 3. if '-cTAG' is present, show only lines after first occurrence of 'TAG'
    #    (tag = "XYZ")

    # NB: comments are considered all lines before a translatable string that
    # start with '#', or empty lines. empty lines do not appear in the output.
    # when '-c' is used, parsing stops when the earliest non-empty, non-comment
    # line is found. when using '-cTAG', parsing stops when the earliest
    # occurrence of "TAG" is found, or a non-empty, non-comment line is found.
    # --------------------------------------------------------------------------

    # (possibly) add comment tag
    if comments is not None:
        cmd += _S_CMD_COMMENT.format(comments)

    # add input file list
    s_sources = [str(src) for src in p_sources_out]
    # quote paths with spaces
    s_sources = [f'"{src}"' for src in s_sources]
    cmd += " ".join(s_sources)

    # run cmd
    # cmd = shlex.split(cmd)
    print(cmd)
    try:
        result = sp.run(cmd, check=True, shell=True, capture_output=True, text=True)
        print(result.stderr)
    except sp.CalledProcessError as e:
        print(e)

    # fix charset in pot
    if _p_pot_file.exists():
        text = _p_pot_file.read_text()
        text = re.sub(
            _R_CHARSET_SCH,
            _R_CHARSET_REP.format(_S_ENCODING),
            text,
            flags=_R_CHARSET_FLAGS,
        )
        _p_pot_file.write_text(text)

    # --------------------------------------------------------------------------
    # 3. init (create po files)
    # --------------------------------------------------------------------------

    # NB: removing a lang from langs will not remove old po/mo files

    # for each lang
    for lang in langs:

        # get path to lang po
        p_file_po = _p_po_dir / _S_FILE_PO.format(lang)

        # ignore existing files (wait for update)
        if p_file_po.exists():
            continue

        # get cmd
        cmd = _S_CMD_INIT.format(
            str(_p_pot_file),
            str(p_file_po),
            lang,
        )

        # run cmd
        cmd = shlex.split(cmd)
        try:
            sp.run(cmd, check=True)
        except sp.CalledProcessError as e:
            print(e)

        # ----------------------------------------------------------------------
        # Get all po files (required for 4, 6, 7)
        # ----------------------------------------------------------------------

        # NB: must be done AFTER init, in case we added a new lang
        l_path_pos = list(_p_po_dir.glob(_S_GLOB_PO, case_sensitive=False))

        # ----------------------------------------------------------------------
        # 4. update
        # ----------------------------------------------------------------------

        # run update for each file separately
        for p_file_po in l_path_pos:

            # get cmd
            cmd = _S_CMD_UPDATE.format(str(p_file_po), str(_p_pot_file))

            # run cmd
            cmd = shlex.split(cmd)
            try:
                sp.run(cmd, check=True)
            except sp.CalledProcessError as e:
                print(e)

        # ----------------------------------------------------------------------
        # NB: step #5 is translate
        # ----------------------------------------------------------------------

        # Nothing to do

        # ----------------------------------------------------------------------
        # 6. Compile
        # ----------------------------------------------------------------------

        # run update for each file separately
        for p_file_po in l_path_pos:

            # get output location
            p_dir_mo = _p_locales_dir / _S_DIR_MO.format(p_file_po.stem)
            p_dir_mo.mkdir(parents=True, exist_ok=True)
            p_file_mo = p_dir_mo / _p_mo_file

            # get cmd
            cmd = _S_CMD_FMT.format(str(p_file_mo), str(p_file_po))

            # run cmd
            cmd = shlex.split(cmd)
            try:
                sp.run(cmd, check=True)
            except sp.CalledProcessError as e:
                print(e)

        # ----------------------------------------------------------------------
        # 7. Desktop
        # ----------------------------------------------------------------------

        # check if we want to do this
        if desk_in and desk_out:

            # fix desktop paths
            desk_in = project_dir / desk_in
            desk_out = project_dir / desk_out

            # write the LINGUAS file by getting get all files in po dir
            list_po_lang = [p_file_po.stem for p_file_po in l_path_pos]
            s_linguas = " ".join(list_po_lang)
            _p_linguas_file.write_text(s_linguas)

            # get cmd
            cmd = _S_CMD_DESK.format(str(desk_in), str(_p_po_dir), str(desk_out))

            # run cmd
            cmd = shlex.split(cmd)
            try:
                sp.run(cmd, check=True)
            except sp.CalledProcessError as e:
                print(e)

# -)
