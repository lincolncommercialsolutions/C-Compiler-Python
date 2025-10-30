import lin.ctypes as ctypes
from lin.errors import CompilerError
from lin.il_gen import ILValue
from lin.tree.expr_base import _RExprNode
from lin.tree.general_nodes import Declaration
from lin.tree.utils import set_type


class _SizeofNode(_RExprNode):

    def __init__(self):
        super().__init__()

    def sizeof_ctype(self, ctype, range, il_code):

        if ctype.is_function():
            err = "sizeof argument cannot have function type"
            raise CompilerError(err, range)

        if ctype.is_incomplete():
            err = "sizeof argument cannot have incomplete type"
            raise CompilerError(err, range)

        out = ILValue(ctypes.unsig_longint)
        il_code.register_literal_var(out, ctype.size)
        return out


class SizeofExpr(_SizeofNode):

    def __init__(self, expr):
        super().__init__()
        self.expr = expr

    def make_il(self, il_code, symbol_table, c):

        dummy_il_code = il_code.copy()
        expr = self.expr.make_il_raw(dummy_il_code, symbol_table, c)
        return self.sizeof_ctype(expr.ctype, self.expr.r, il_code)


class SizeofType(_SizeofNode, Declaration):

    def __init__(self, node):
        _SizeofNode.__init__(self)
        Declaration.__init__(self, node)

    def make_il(self, il_code, symbol_table, c):

        self.set_self_vars(il_code, symbol_table, c)
        base_type, _ = self.make_specs_ctype(self.node.specs, False)
        ctype, _ = self.make_ctype(self.node.decls[0], base_type)
        return self.sizeof_ctype(ctype, self.node.decls[0].r, il_code)


class Cast(Declaration, _RExprNode):


    def __init__(self, node, expr):
        Declaration.__init__(self, node)
        _RExprNode.__init__(self)

        self.expr = expr

    def make_il(self, il_code, symbol_table, c):

        self.set_self_vars(il_code, symbol_table, c)
        base_type, _ = self.make_specs_ctype(self.node.specs, False)
        ctype, _ = self.make_ctype(self.node.decls[0], base_type)

        if not ctype.is_void() and not ctype.is_scalar():
            err = "can only cast to scalar or void type"
            raise CompilerError(err, self.node.decls[0].r)

        il_value = self.expr.make_il(il_code, symbol_table, c)
        if not il_value.ctype.is_scalar():
            err = "can only cast from scalar type"
            raise CompilerError(err, self.r)

        return set_type(il_value, ctype, il_code)