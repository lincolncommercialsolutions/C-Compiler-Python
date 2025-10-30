import lin.ctypes as ctypes
import lin.il_cmds.math as math_cmds
import lin.il_cmds.value as value_cmds
from lin.errors import CompilerError
from lin.il_gen import ILValue
from lin.tree.expr_base import _RExprNode
from lin.tree.utils import set_type, shift_into_range


class _IncrDecr(_RExprNode):

    def __init__(self, expr):
        super().__init__()
        self.expr = expr

    descrip = None
    cmd = None
    return_new = None

    def make_il(self, il_code, symbol_table, c):
        lval = self.expr.lvalue(il_code, symbol_table, c)

        if not lval or not lval.modable():
            err = f"operand of {self.descrip} operator not a modifiable lvalue"
            raise CompilerError(err, self.expr.r)

        val = self.expr.make_il(il_code, symbol_table, c)
        one = ILValue(val.ctype)
        if val.ctype.is_arith():
            il_code.register_literal_var(one, 1)
        elif val.ctype.is_pointer() and val.ctype.arg.is_complete():
            il_code.register_literal_var(one, val.ctype.arg.size)
        elif val.ctype.is_pointer():
            err = "invalid arithmetic on pointer to incomplete type"
            raise CompilerError(err, self.expr.r)
        else:
            err = f"invalid type for {self.descrip} operator"
            raise CompilerError(err, self.expr.r)

        new_val = ILValue(val.ctype)

        if self.return_new:
            il_code.add(self.cmd(new_val, val, one))
            lval.set_to(new_val, il_code, self.expr.r)
            return new_val
        else:
            old_val = ILValue(val.ctype)
            il_code.add(value_cmds.Set(old_val, val))
            il_code.add(self.cmd(new_val, val, one))
            lval.set_to(new_val, il_code, self.expr.r)
            return old_val


class PreIncr(_IncrDecr):

    descrip = "increment"
    cmd = math_cmds.Add
    return_new = True


class PostIncr(_IncrDecr):

    descrip = "increment"
    cmd = math_cmds.Add
    return_new = False


class PreDecr(_IncrDecr):

    descrip = "decrement"
    cmd = math_cmds.Subtr
    return_new = True


class PostDecr(_IncrDecr):

    descrip = "decrement"
    cmd = math_cmds.Subtr
    return_new = False


class _ArithUnOp(_RExprNode):

    descrip = None
    opnd_descrip = "arithmetic"
    cmd = None

    def __init__(self, expr):
        super().__init__()
        self.expr = expr

    def make_il(self, il_code, symbol_table, c):
        expr = self.expr.make_il(il_code, symbol_table, c)
        if not self._check_type(expr):
            err = f"{self.descrip} requires {self.opnd_descrip} type operand"
            raise CompilerError(err, self.expr.r)
        if expr.ctype.size < 4:
            expr = set_type(expr, ctypes.integer, il_code)
        if self.cmd:
            out = ILValue(expr.ctype)
            if expr.literal:
                val = self._arith_const(expr.literal.val, expr.ctype)
                val = shift_into_range(val, expr.ctype)
                il_code.register_literal_var(out, val)
            else:
                il_code.add(self.cmd(out, expr))
            return out
        return expr

    def _check_type(self, expr):


        return expr.ctype.is_arith()

    def _arith_const(self, expr, ctype):
        raise NotImplementedError


class UnaryPlus(_ArithUnOp):

    descrip = "unary plus"


class UnaryMinus(_ArithUnOp):

    descrip = "unary minus"
    cmd = math_cmds.Neg

    def _arith_const(self, expr, ctype):
        return -shift_into_range(expr, ctype)


class Compl(_ArithUnOp):

    descrip = "bit-complement"
    opnd_descrip = "integral"
    cmd = math_cmds.Not

    def _check_type(self, expr):
        return expr.ctype.is_integral()

    def _arith_const(self, expr, ctype):
        return ~shift_into_range(expr, ctype)