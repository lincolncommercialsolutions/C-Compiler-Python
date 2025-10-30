import lin.ctypes as ctypes
import lin.tree.general_nodes as general_nodes
from lin.ctypes import ArrayCType
from lin.errors import CompilerError
from lin.il_gen import ILValue
from lin.tree.expr_base import _RExprNode, _LExprNode
from lin.tree.utils import DirectLValue


class MultiExpr(_RExprNode):

    def __init__(self, left, right, op):
        super().__init__()
        self.left = left
        self.right = right
        self.op = op

    def make_il(self, il_code, symbol_table, c):
        self.left.make_il(il_code, symbol_table, c)
        return self.right.make_il(il_code, symbol_table, c)


class Number(_RExprNode):

    def __init__(self, number):
        super().__init__()
        self.number = number

    def make_il(self, il_code, symbol_table, c):

        v = int(str(self.number))

        if ctypes.int_min <= v <= ctypes.int_max:
            il_value = ILValue(ctypes.integer)
        elif ctypes.long_min <= v <= ctypes.long_max:
            il_value = ILValue(ctypes.longint)
        else:
            err = "integer literal too large to be represented by any " \
                  "integer type"
            raise CompilerError(err, self.number.r)

        il_code.register_literal_var(il_value, v)
        return il_value


class String(_LExprNode):



    def __init__(self, chars):
        super().__init__()
        self.chars = chars

    def _lvalue(self, il_code, symbol_table, c):
        il_value = ILValue(ArrayCType(ctypes.char, len(self.chars)))
        il_code.register_string_literal(il_value, self.chars)
        return DirectLValue(il_value)


class Identifier(_LExprNode):

    def __init__(self, identifier):
        super().__init__()
        self.identifier = identifier

    def _lvalue(self, il_code, symbol_table, c):
        var = symbol_table.lookup_variable(self.identifier)
        return DirectLValue(var)


class ParenExpr(general_nodes.Node):


    def __init__(self, expr):
        super().__init__()
        self.expr = expr

    def lvalue(self, il_code, symbol_table, c):
        return self.expr.lvalue(il_code, symbol_table, c)

    def make_il(self, il_code, symbol_table, c):
        return self.expr.make_il(il_code, symbol_table, c)

    def make_il_raw(self, il_code, symbol_table, c):
        return self.expr.make_il_raw(il_code, symbol_table, c)