<!----------------------------------------------------------------------------->
<!-- Project : CNPot                                           /          \  -->
<!-- Filename: README.md                                      |     ()     | -->
<!-- Date    : 12/10/2026                                     |            | -->
<!-- Author  : cyclopticnerve                                 |   \____/   | -->
<!-- License : WTFPLv2                                         \          /  -->
<!----------------------------------------------------------------------------->

# ![Logo](images/cnpot.png) CNPot

## "It mostly works" ™©®

[![No-AI](images/no_ai.png)](https://notbyai.fyi/ "https://notbyai.fyi/")<br>
**No AI was used to generate this code.**<br>

[![License: WTFPLv2](images/wtfpl.svg)](http://www.wtfpl.net)

<!-- __RM_SHORT_DESC__ -->
Like Babel, but terrible!
<!-- __RM_SHORT_DESC__ -->

<!-- __RM_VERSION__ -->
Version 0.0.0
<!-- __RM_VERSION__ -->

<!-- __RM_SCREENSHOT__ -->
<!-- __RM_SCREENSHOT__ -->

## Table of Contents
- [About](#about)
- [Requirements](#requirements)
- [Downloading](#downloading)
- [Installing](#installing)
- [Usage](#usage)
- [Uninstalling](#uninstalling)
- [Documentation](#documentation)
- [Developing](#developing)
- [Issues](#issues)
- [Notes](#notes)

## About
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

## Requirements
<!-- __RM_DEPS__ -->
[Python 3.14+](https://python.org)
<!-- __RM_DEPS__ -->

## Downloading
There are two ways to get the code:

1. Download the [latest
release](https://github.com/cyclopticnerve/CNPot/releases/latest)
(the **'cnpot-\<version\>.zip'** file should work on all platforms).

2. Or you can clone the git repo to get the latest (and often broken) code from
   the main branch:
   ```bash
   user@host:~/Downloads$ git clone https://github.com/cyclopticnerve/CNPot
   ```

## Installing
<!-- __RM_PKG__ -->
There are also two ways to get CNPot into your project.<br>
Run these commands from your project directory.

First make sure you have a venv and it is active:
```bash
user@host:~/MyProject$  python -m venv .venv
user@host:~/MyProject$ . .venv/bin/activate
```

### Manually
If you downloaded the zip file:
```bash
(venv) user@host:~/MyProject$ python -m pip3 install /path/to/cnpot-<version>.zip
```

Or if you cloned the repo:
```bash
(venv) user@host:~/MyProject$ python -m pip3 install /path/to/CNPot
```

### Automagically
Add this line to your project's 'requirements.txt' file:
```bash
CNPot @ git+https://github.com/cyclopticnerve/CNPot@<tag>
```
where \<tag\> is the tag you want, such as 'v0.0.1', etc.

Then run:
```bash
(venv) user@host:~/MyProject$ python -m pip3 install -r requirements.txt
```
<!-- __RM_PKG__ -->


## Usage
Read the full [documentation](https://cyclopticnerve.github.io/CNPot).

## Uninstalling
<!-- __RM_PKG__ -->
In your project folder:
```bash
$ . .venv/bin/activate
$ python -m pip uninstall cnpot
```
<!-- __RM_PKG__ -->


## Documentation
See the full [documentation](https://cyclopticnerve.github.io/CNPot).

## Developing
If you are developing this project, make sure you run the "develop.py" script
first to create the proper virtual environment and install the requirements (if
any).

## IF YOU ARE USING VSCODE, MAKE SURE YOU SET THE PYTHON VENV CORRECTLY!!!

## Issues
xgettext does not play well with Paths that have spaces in them. It should
still work, but you will get weird Unicode characters in your .pot/.po files. I
am working on this.

## Notes
10/10, no notes.

-)

<!-- -) -->
