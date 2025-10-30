import copy

import lin.token_kinds as token_kinds


class CType:


    def __init__(self, size, const=False):
        self.size = size
        self.const = const

        self._bool = False

        self._orig = self

    def weak_compat(self, other):

        raise NotImplementedError

    def is_complete(self):
        return False

    def is_incomplete(self):

        return False

    def is_object(self):
        return False

    def is_arith(self):
        return False

    def is_integral(self):
        return False

    def is_pointer(self):
        return False

    def is_function(self):
        return False

    def is_void(self):
        return False

    def is_bool(self):
        return self._bool

    def is_array(self):
        return False

    def is_struct_union(self):
        return False

    def make_unsigned(self):
        raise NotImplementedError

    def compatible(self, other):
        return self.weak_compat(other) and self.const == other.const

    def is_scalar(self):
        return self.is_arith() or self.is_pointer()

    def is_const(self):
        return self.const

    def make_const(self):
        const_self = copy.copy(self)
        const_self.const = True
        return const_self

    def make_unqual(self):
        unqual_self = copy.copy(self)
        unqual_self.const = False
        return unqual_self


class IntegerCType(CType):




    def __init__(self, size, signed):
        self.signed = signed
        super().__init__(size)

    def weak_compat(self, other):

        return (other._orig == self._orig and self.signed == other.signed
                and self.is_bool() == other.is_bool())

    def is_complete(self):
        return True

    def is_object(self):
        return True

    def is_arith(self):
        return True

    def is_integral(self):
        return True

    def make_unsigned(self):
        unsig_self = copy.copy(self)
        unsig_self.signed = False
        return unsig_self


class VoidCType(CType):



    def __init__(self):
        super().__init__(1)

    def weak_compat(self, other):
        return other.is_void()

    def is_incomplete(self):
        return True

    def is_void(self):
        return True

    def is_object(self):
        return True


class PointerCType(CType):



    def __init__(self, arg, const=False):
        self.arg = arg
        super().__init__(8, const)

    def weak_compat(self, other):
        return other.is_pointer() and self.arg.compatible(other.arg)

    def is_complete(self):
        return True

    def is_pointer(self):
        return True

    def is_object(self):
        return True


class ArrayCType(CType):



    def __init__(self, el, n):
        self.el = el
        self.n = n
        super().__init__((n or 1) * self.el.size)

    def compatible(self, other):
        return (other.is_array() and self.el.compatible(other.el)
                and (self.n is None or other.n is None or self.n == other.n))

    def is_complete(self):
        return self.n is not None

    def is_incomplete(self):
        return not self.is_complete()

    def is_object(self):
        return True

    def is_array(self):
        return True


class FunctionCType(CType):


    def __init__(self, args, ret, no_info):
        self.args = args
        self.ret = ret
        self.no_info = no_info
        super().__init__(1)

    def weak_compat(self, other):

        if not other.is_function():
            return False
        elif not self.ret.compatible(other.ret):
            return False
        elif not self.no_info and not other.no_info:
            if len(self.args) != len(other.args):
                return False
            elif any(not a1.compatible(a2) for a1, a2 in
                     zip(self.args, other.args)):
                return False


        return True

    def is_function(self):
        return True


class _UnionStructCType(CType):



    def __init__(self, tag, members=None):
        self.tag = tag
        self.members = members
        self.offsets = {}
        super().__init__(1)

    def weak_compat(self, other):

        return self._orig is other._orig

    def is_complete(self):
        return self.members is not None

    def is_incomplete(self):
        return not self.is_complete()

    def is_object(self):
        return True

    def is_struct_union(self):
        return True

    def get_offset(self, member):

        return self.offsets.get(member, (None, None))

    def set_members(self, members):

        raise NotImplementedError


class StructCType(_UnionStructCType):

    def set_members(self, members):
        self.members = members

        cur_offset = 0
        for member, ctype in members:
            self.offsets[member] = cur_offset, ctype
            cur_offset += ctype.size

        self.size = cur_offset


class UnionCType(_UnionStructCType):


    def set_members(self, members):
        self.members = members
        self.size = max([ctype.size for _, ctype in members], default=0)
        for member, ctype in members:
            self.offsets[member] = 0, ctype




void = VoidCType()

bool_t = IntegerCType(1, False)
bool_t._bool = True

char = IntegerCType(1, True)
unsig_char = IntegerCType(1, False)
unsig_char_max = 255

short = IntegerCType(2, True)
unsig_short = IntegerCType(2, False)

integer = IntegerCType(4, True)
unsig_int = IntegerCType(4, False)
int_max = 2147483647
int_min = -2147483648

longint = IntegerCType(8, True)
unsig_longint = IntegerCType(8, False)
long_max = 9223372036854775807
long_min = -9223372036854775808


simple_types = {token_kinds.void_kw: void,
                token_kinds.bool_kw: bool_t,
                token_kinds.char_kw: char,
                token_kinds.short_kw: short,
                token_kinds.int_kw: integer,
                token_kinds.long_kw: longint}