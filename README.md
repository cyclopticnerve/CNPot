<!----------------------------------------------------------------------------->
<!-- Project : CNPot                                           /          \  -->
<!-- Filename: README.md                                      |     ()     | -->
<!-- Date    : 12/10/2026                                     |            | -->
<!-- Author  : cyclopticnerve                                 |   \____/   | -->
<!-- License : WTFPLv2                                         \          /  -->
<!----------------------------------------------------------------------------->

# ![Logo](images/cnpot.png) CNPot

## "It mostly works" ™©®
Like [Babel](https://babel.pocoo.org/en/latest/
"https://babel.pocoo.org/en/latest/"), but terrible!

[![No-AI](images/no_ai.png)](https://notbyai.fyi/ "https://notbyai.fyi/")<br>
**No AI was used to generate this code.**<br>
(Maybe to answer some questions, but that's it.)

[![License: WTFPLv2](https://img.shields.io/badge/License-WTFPL-brightgreen.svg)](http://www.wtfpl.net)

<!-- __RM_SHORT_DESC__ -->
Short description
<!-- __RM_SHORT_DESC__ -->

<!-- __RM_VERSION__ -->
Version 0.0.0
<!-- __RM_VERSION__ -->

<!-- __RM_SCREENSHOT__ -->
<!-- __RM_SCREENSHOT__ -->

## Table of Contents
- [Requirements](#requirements)
- [Downloading](#downloading)
- [Installing](#installing)
- [Usage](#usage)
- [Uninstalling](#uninstalling)
- [Documentation](#documentation)
- [Developing](#developing)
- [Notes](#notes)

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
```widget:task-progress
```


## Usage
Read the full [documentation](https://cyclopticnerve.github.io/CNPot).

## Uninstalling
<!-- __RM_PKG__ -->
In your project folder:
```bash
user@host:~/MyProject$ . .venv/bin/activate
(venv) user@host:~/MyProject$ python -m pip uninstall cnpot
```
<!-- __RM_PKG__ -->

## Documentation
See the full [documentation](https://cyclopticnerve.github.io/CNPot).

## Developing
If you are developing this project, make sure you run the "develop.py" script
first to create the proper virtual environment and install the requirements (if
any).

## Notes
10/10, no notes.

-)
<!-- -) -->
