"""docstring"""

# ------------------------------------------------------------------------------
# imports

# system imports
from gettext import translation
from pathlib import Path

# ------------------------------------------------------------------------------
# constants

# project dir rel to this file
P_PRJ_DIR = Path(__file__).parents[3].resolve()  # MyProject

# NB: very important to match cnpot.main!!!
S_DOMAIN = P_PRJ_DIR.name
P_LOCALE = P_PRJ_DIR / "i18n/locales"

# ------------------------------------------------------------------------------
# get gettext stuff

# get translation object and shorthand its methods
t = translation(S_DOMAIN, P_LOCALE, fallback=True)
_ = t.gettext
_p = t.ngettext

# -)
