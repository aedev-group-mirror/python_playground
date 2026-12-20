"""
proof that BaseMixin.method() get called exactly once and after Mixin4.method() via MRO
and that an abstract method could contain code (and a super()-call) that would get executed
"""
from abc import ABC, abstractmethod


class BaseMixin:
    def method(self, deep: int):
        print(__class__.__name__, "---", deep)


class Mixin1(BaseMixin):
    def method(self, deep: int):
        print(__class__.__name__, "in", deep)
        super().method(deep + 1)
        print(__class__.__name__, "out", deep)


class Mixin2:
    """ has no base/mixin class, but gets called and does call next class method in the MRO """
    def method(self, deep: int):
        print(__class__.__name__, "in", deep)
        super().method(deep + 1)
        print(__class__.__name__, "out", deep)


class Mixin3:
    """ has no method() but does not break/stop the MRO-super()-chain """
    def caller(self, deep: int):
        print(__class__.__name__, "in", deep)
        self.method(deep + 1)
        print(__class__.__name__, "out", deep)


class Mixin4a1(ABC):
    """ has empty/normal abstract method() which does break/stop the super()-chain """
    @abstractmethod
    def method(self, deep: int): ...    # gets called although abstract and breaks the MRO chain because of no super()


class Mixin4a2(ABC):
    """ has non-empty abstract method() which does not break/stop the super()-chain """
    @abstractmethod
    def method(self, deep: int):
        print(__class__.__name__, "in", deep)
        super().method(deep + 1)
        print(__class__.__name__, "out", deep)


class Mixin5(BaseMixin):
    def method(self, deep: int):
        print(__class__.__name__, "in", deep)
        super().method(deep + 1)
        print(__class__.__name__, "out", deep)


print("============================", "proof with Mixin4a1, empty abstract method() breaks the MRO-super()-chain")


class C1(Mixin1, Mixin2, Mixin3, Mixin4a1, Mixin5):
    def method(self, deep: int):
        print(__class__.__name__, "in", deep)
        super().method(deep + 1)
        print(__class__.__name__, "out", deep)


c = C1()
c.method(0)
print("-----------------", "indirect calling method() via caller()")
c.caller(99)


print("============================", "2nd proof with Mixin4a2, implementing abstract method with code")


class C2(Mixin1, Mixin2, Mixin3, Mixin4a2, Mixin5):
    def method(self, deep: int):
        print(__class__.__name__, "in", deep)
        super().method(deep + 1)
        print(__class__.__name__, "out", deep)


c = C2()
c.method(0)
print("-----------------", "indirect calling method() via caller()")
c.caller(99)
