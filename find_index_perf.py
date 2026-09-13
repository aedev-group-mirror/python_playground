""" compares performance of:
  - next((_idx for _idx, _item in enumerate(searched_list) if _item == item_to_find), -1)
  - list.index variant1: searched_list.index(item_to_find) w/ try/except ValueError (see also :func:`ae.base.list_find`)
  - list.index variant2: searched_list.index(item_to_find) if item_to_find in searched_list else -1
"""
import timeit
import random
import string

from ae.base import list_find


STR_ITEM_TO_FIND = "___STDERR_BEGIN___"


def find_next_variant(searched_list, item_to_find):
    return next((idx for idx, item in enumerate(searched_list) if item == item_to_find), -1)


def list_find_variant1(searched_list, item_to_find):
    try:
        return searched_list.index(item_to_find)
    except ValueError:
        return -1


def list_find_variant2(searched_list, item_to_find):
    return searched_list.index(item_to_find) if item_to_find in searched_list else -1


def _make_lines(n, item_to_find_pos=None):
    lines = [
        "".join(random.choices(string.ascii_letters, k=20))
        for _ in range(n)
    ]
    if item_to_find_pos is not None:
        lines[item_to_find_pos] = STR_ITEM_TO_FIND
    return lines


def test_correctness():
    scenarios = {
        "item_to_find_at_begin": _make_lines(1000, item_to_find_pos=0),
        "item_to_find_in_middle": _make_lines(1000, item_to_find_pos=500),
        "item_to_find_at_end": _make_lines(1000, item_to_find_pos=999),
        "no_item_to_find": _make_lines(1000, item_to_find_pos=None),
        "no_item_empty_list": [],
        "multiple_item_to_find": (_make_lines(1000, item_to_find_pos=100)[:200]
                                  + [STR_ITEM_TO_FIND] * 3
                                  + _make_lines(1000, item_to_find_pos=None)[203:1000]),
    }

    for name, lines in scenarios.items():
        result_next = find_next_variant(lines, STR_ITEM_TO_FIND)
        result_index1 = list_find_variant1(lines, STR_ITEM_TO_FIND)
        result_index2 = list_find_variant2(lines, STR_ITEM_TO_FIND)
        assert result_next == result_index1 == result_index2, (
            f"correctness mismatch in szenario '{name}': "
            f"next={result_next}, index1={result_index1}, index2={result_index2}"
        )
        print(f"\n✓ {name}: all three variants resulting in {result_next}")

    print("\ndone correctness test\n")


def test_performance(n=100_000, repeat=5, number=50):
    scenarios = {
        "item_to_find at begin":  _make_lines(n, item_to_find_pos=0),
        "item_to_find middle": _make_lines(n, item_to_find_pos=n // 2),
        "item_to_find at end":    _make_lines(n, item_to_find_pos=n - 1),
        "no item_to_find":       _make_lines(n, item_to_find_pos=None),
    }

    print(f"\nperformance-test w/ n={n} items, {repeat}x{number} times\n")
    header = (f"{'szenario':<21}{'next()+enumerate':>21}"
              f"{'list.index-try':>15}{'speedup':>9}"
              f"{'list.index-if ':>15}{'speedup':>9}"
              f"{'ae.base-var   ':>15}{'speedup':>9}")
    print(header)
    print("-" * len(header))

    for name, lines in scenarios.items():
        t_next = min(timeit.repeat(
            lambda: find_next_variant(lines, STR_ITEM_TO_FIND),
            repeat=repeat, number=number
        )) / number

        t_index1 = min(timeit.repeat(
            lambda: list_find_variant1(lines, STR_ITEM_TO_FIND),
            repeat=repeat, number=number
        )) / number

        t_index2 = min(timeit.repeat(
            lambda: list_find_variant2(lines, STR_ITEM_TO_FIND),
            repeat=repeat, number=number
        )) / number

        t_index3 = min(timeit.repeat(
            lambda: list_find(lines, STR_ITEM_TO_FIND),
            repeat=repeat, number=number
        )) / number

        print(f"{name:<21}{t_next*1e6:>19.2f}µs"
              f"{t_index1*1e6:>13.2f}µs{t_next / t_index1 if t_index1 > 0 else float("inf"):>9.2f}"
              f"{t_index2*1e6:>13.2f}µs{t_next / t_index2 if t_index2 > 0 else float("inf"):>9.2f}"
              f"{t_index3*1e6:>13.2f}µs{t_next / t_index3 if t_index3 > 0 else float("inf"):>9.2f}")


if __name__ == "__main__":
    test_correctness()
    test_performance()
