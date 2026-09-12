""" python dict tests """
from timeit import timeit


def test_item_get_with_and_without_in_check(capsys):
    with_chk = timeit('''\
from typing import Any

def default_dict_with_in_check(init_kwargs: dict[str, Any], widget: Any):
    """ ensure that the passed dict contains item and sub-item. """
    if 'tap_kwargs' not in init_kwargs:
        init_kwargs['tap_kwargs'] = {}
    tap_kwargs = init_kwargs['tap_kwargs']

    if 'tap_widget' not in tap_kwargs:
        tap_kwargs['tap_widget'] = widget

    if 'popup_kwargs' not in tap_kwargs:
        tap_kwargs['popup_kwargs'] = {}
    popup_kwargs = tap_kwargs['popup_kwargs']
    if 'opener' not in popup_kwargs:
        popup_kwargs['opener'] = widget

default_dict_with_in_check({}, object())
        ''')

    without = timeit('''\
from typing import Any

def default_dict_with_get(init_kwargs: dict[str, Any], widget: Any):
    """ ensure that the passed dict contains item and sub-item. """
    init_kwargs['tap_kwargs'] = tap_kwargs = init_kwargs.get('tap_kwargs', {})
    tap_kwargs['tap_widget'] = tap_kwargs.get('tap_widget', widget)
    tap_kwargs['popup_kwargs'] = popup_kwargs = tap_kwargs.get('popup_kwargs', {})
    popup_kwargs['opener'] = popup_kwargs.get('opener', widget)

default_dict_with_get({}, object())
''')

    with capsys.disabled():
        print(f"item_get_check performance {with_chk=} {without=}")
    assert True
