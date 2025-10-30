from lin.ctypes import PointerCType
from lin.tree.base_nodes import Node
from lin.tree.utils import set_type


class _ExprNode(Node):

    def __init__(self):
        super().__init__()

    def make_il(self, il_code, symbol_table, c):


        raise NotImplementedError

    def make_il_raw(self, il_code, symbol_table, c):
        raise NotImplementedError

    def lvalue(self, il_code, symbol_table, c):

        raise NotImplementedError


class _RExprNode(_ExprNode):

    def __init__(self):
        Node.__init__(self)
        self._cache_raw_ilvalue = None

    def make_il(self, il_code, symbol_table, c):
        raise NotImplementedError

    def make_il_raw(self, il_code, symbol_table, c):
        return self.make_il(il_code, symbol_table, c)

    def lvalue(self, il_code, symbol_table, c):
        return None


class _LExprNode(_ExprNode):



    def __init__(self):
        super().__init__()
        self._cache_lvalue = None

    def make_il(self, il_code, symbol_table, c):
        lvalue = self.lvalue(il_code, symbol_table, c)

        if lvalue.ctype().is_array():
            addr = lvalue.addr(il_code)
            return set_type(addr, PointerCType(lvalue.ctype().el), il_code)

        elif lvalue.ctype().is_function():
            return lvalue.addr(il_code)

        else:
            return lvalue.val(il_code)

    def make_il_raw(self, il_code, symbol_table, c):
        return self.lvalue(il_code, symbol_table, c).val(il_code)

    def lvalue(self, il_code, symbol_table, c):
        if not self._cache_lvalue:
            self._cache_lvalue = self._lvalue(il_code, symbol_table, c)
        return self._cache_lvalue

    def _lvalue(self, il_code, symbol_table, c):

        raise NotImplementedError