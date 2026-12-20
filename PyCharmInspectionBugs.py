""" RST-formatted docstring

The following RST reference continuing on the next line, e.g., like
:meth:`any_modul.any_function` is showing the error in line 3:
"There should be no space before a colon and a single space after it"

The same inspection warning is shown for the following code examples at the walrus-operator::

    kwargs = {}
    if ini_touch := kwargs.pop('touch_event', None):
        ini_touch.grab()
        touch_pos = ini_touch.pos

"""
import os
from typing import Any


def fun_with_str_arg(arg: str) -> None:
    print(arg)


fun_with_str_arg(os.path.join(os.path.join("..", "tst"), "test" + '.py'))


kwargs = {'any': "any"}
if ini_touch := kwargs.pop('touch_event', None):
    ini_touch.grab()
    touch_pos = ini_touch.pos
# .. additionally, the following errors are shown on the walrus-operator:
# PEP 8: E225 missing whitespace around operator
# PEP 8: E231 missing whitespace after ':'
# PEP 8: E701 multiple statements on one line (colon)


class AnyClass:
    attr = None


# item_val cannot be None within the if block of the following code example, but PyCharm is showing the
# inspection "Cannot find reference 'grab' in 'None'"  for .grab() and .pos::
typed_dict: dict[str, AnyClass | None] = {'any': AnyClass()}
if item_val := typed_dict.get('xxx', None):
    item_val.method()
    touch_pos = item_val.attr
typed_dict = {'any': None}
if item_val := typed_dict.get('xxx', None):
    item_val.method()
    touch_pos = item_val.attr
