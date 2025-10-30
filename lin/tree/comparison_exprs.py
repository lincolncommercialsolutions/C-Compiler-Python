import lin.ctypes as ctypes
import lin.il_cmds.compare as compare_cmds
from lin.errors import CompilerError
from lin.il_gen import ILValue
from lin.tree.arithmetic_exprs import _ArithBinOp
from lin.tree.utils import set_type, check_cast, report_err


class _Equality(_ArithBinOp):

    eq_il_cmd = None

    def __init__(self, left, right, op):
        super().__init__(left, right, op)

    def _arith(self, left, right, il_code):
        out = ILValue(ctypes.integer)
        il_code.add(self.eq_il_cmd(out, left, right))
        return out

    def _nonarith(self, left, right, il_code):

        if (left.ctype.is_pointer()
             and getattr(right.literal, "val", None) == 0):
            right = set_type(right, left.ctype, il_code)
        elif (right.ctype.is_pointer()
              and getattr(left.literal, "val", None) == 0):
            left = set_type(left, right.ctype, il_code)

        if not left.ctype.is_pointer() or not right.ctype.is_pointer():
            with report_err():
                err = "comparison between incomparable types"
                raise CompilerError(err, self.op.r)

        elif left.ctype.arg.is_void():
            check_cast(right, left.ctype, self.op.r)
            right = set_type(right, left.ctype, il_code)
        elif right.ctype.arg.is_void():
            check_cast(left, right.ctype, self.op.r)
            left = set_type(left, right.ctype, il_code)

        elif not left.ctype.compatible(right.ctype):
            with report_err():
                err = "comparison between distinct pointer types"
                raise CompilerError(err, self.op.r)

        out = ILValue(ctypes.integer)
        il_code.add(self.eq_il_cmd(out, left, right))
        return out


class Equality(_Equality):

    eq_il_cmd = compare_cmds.EqualCmp


class Inequality(_Equality):

    eq_il_cmd = compare_cmds.NotEqualCmp


class _Relational(_ArithBinOp):

    comp_cmd = None

    def __init__(self, left, right, op):
        super().__init__(left, right, op)

    def _arith(self, left, right, il_code):
        out = ILValue(ctypes.integer)
        il_code.add(self.comp_cmd(out, left, right))
        return out

    def _nonarith(self, left, right, il_code):

        if not left.ctype.is_pointer() or not right.ctype.is_pointer():
            err = "comparison between incomparable types"
            raise CompilerError(err, self.op.r)
        elif not left.ctype.compatible(right.ctype):
            err = "comparison between distinct pointer types"
            raise CompilerError(err, self.op.r)

        out = ILValue(ctypes.integer)
        il_code.add(self.comp_cmd(out, left, right))
        return out


class LessThan(_Relational):
    comp_cmd = compare_cmds.LessCmp


class GreaterThan(_Relational):
    comp_cmd = compare_cmds.GreaterCmp


class LessThanOrEq(_Relational):
    comp_cmd = compare_cmds.LessOrEqCmp


class GreaterThanOrEq(_Relational):
    comp_cmd = compare_cmds.GreaterOrEqCmp