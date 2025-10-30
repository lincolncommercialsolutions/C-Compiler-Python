import lin.ctypes as ctypes
import lin.il_cmds.control as control_cmds
import lin.il_cmds.value as value_cmds
from lin.errors import CompilerError
from lin.il_gen import ILValue
from lin.tree.expr_base import _RExprNode


class _BoolAndOr(_RExprNode):

    def __init__(self, left, right, op):
        super().__init__()
        self.left = left
        self.right = right
        self.op = op

    jump_cmd = None

    initial_value = 1

    def make_il(self, il_code, symbol_table, c):
        out = ILValue(ctypes.integer)

        init = ILValue(ctypes.integer)
        il_code.register_literal_var(init, self.initial_value)

        other = ILValue(ctypes.integer)
        il_code.register_literal_var(other, 1 - self.initial_value)

        set_out = il_code.get_label()

        end = il_code.get_label()

        err = f"'{str(self.op)}' operator requires scalar operands"
        left = self.left.make_il(il_code, symbol_table, c)
        if not left.ctype.is_scalar():
            raise CompilerError(err, self.left.r)

        il_code.add(value_cmds.Set(out, init))
        il_code.add(self.jump_cmd(left, set_out))
        right = self.right.make_il(il_code, symbol_table, c)
        if not right.ctype.is_scalar():
            raise CompilerError(err, self.right.r)

        il_code.add(self.jump_cmd(right, set_out))
        il_code.add(control_cmds.Jump(end))
        il_code.add(control_cmds.Label(set_out))
        il_code.add(value_cmds.Set(out, other))
        il_code.add(control_cmds.Label(end))
        return out


class BoolAnd(_BoolAndOr):

    jump_cmd = control_cmds.JumpZero
    initial_value = 1


class BoolOr(_BoolAndOr):

    jump_cmd = control_cmds.JumpNotZero
    initial_value = 0


class BoolNot(_RExprNode):

    def __init__(self, expr):
        super().__init__()
        self.expr = expr

    def make_il(self, il_code, symbol_table, c):

        expr = self.expr.make_il(il_code, symbol_table, c)
        if not expr.ctype.is_scalar():
            err = "'!' operator requires scalar operand"
            raise CompilerError(err, self.r)

        out = ILValue(ctypes.integer)

        zero = ILValue(ctypes.integer)
        il_code.register_literal_var(zero, "0")

        one = ILValue(ctypes.integer)
        il_code.register_literal_var(one, "1")

        end = il_code.get_label()

        il_code.add(value_cmds.Set(out, one))
        il_code.add(control_cmds.JumpZero(expr, end))
        il_code.add(value_cmds.Set(out, zero))
        il_code.add(control_cmds.Label(end))

        return out