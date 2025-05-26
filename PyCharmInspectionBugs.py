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

# ini_touch cannot be None within the if block of the following code example, but PyCharm is showing the
# inspection "Cannot find reference 'grab' in 'None'"  for .grab() and .pos::
kwargs = {'any': "any"}
if ini_touch := kwargs.pop('touch_event', None):
    ini_touch.grab()
    touch_pos = ini_touch.pos
# .. additionally, the following errors are shown on the walrus-operator:
# PEP 8: E225 missing whitespace around operator
# PEP 8: E231 missing whitespace after ':'
# PEP 8: E701 multiple statements on one line (colon)
