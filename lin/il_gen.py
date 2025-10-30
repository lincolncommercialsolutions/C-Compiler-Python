from collections import namedtuple
from copy import copy

from lin.ctypes import CType
import lin.il_cmds.control as control_cmds
from lin.errors import CompilerError


class ILCode:

    def __init__(self):
        self.commands = {}
        self.cur_func = None

        self.label_num = 0

        self.static_inits = {}
        self.literals = {}
        self.string_literals = {}

    def copy(self):

        new = ILCode()
        new.commands = {name: self.commands[name].copy()
                        for name in self.commands}
        new.cur_func = self.cur_func
        self.label_num = self.label_num
        self.static_inits = self.static_inits.copy()
        self.literals = self.literals.copy()
        self.string_literals = self.string_literals.copy()
        return new

    def start_func(self, func):

        self.cur_func = func
        self.commands[func] = []

    def add(self, command):


        self.commands[self.cur_func].append(command)

    def always_returns(self):
        return (self.commands[self.cur_func]
                and isinstance(self.commands[self.cur_func][-1],
                               control_cmds.Return))

    def register_literal_var(self, il_value, value):

        il_value.literal = IntegerLiteral(value)
        self.literals[il_value] = value

    def register_string_literal(self, il_value, chars):


        il_value.literal = StringLiteral(chars)
        self.string_literals[il_value] = chars

    def static_initialize(self, il_value, init_val):

        self.static_inits[il_value] = init_val

    def get_label(self):

        from lin.asm_gen import ASMCode
        return ASMCode.get_label()


class ILValue:


    def __init__(self, ctype):
        self.ctype = ctype
        self.literal = None

    def __str__(self):
        return f'{id(self) % 1000:03}'

    def __repr__(self):
        return str(self)


class _Literal:
    def __init__(self, val):
        self.val = val


class IntegerLiteral(_Literal):
    def __init__(self, val):
        super().__init__(int(val))


class StringLiteral(_Literal):
    def __init__(self, val):
        super().__init__(str(val))


class SymbolTable:

    Tables = namedtuple('Tables', ['vars', 'structs'])

    UNDEFINED = 1
    TENTATIVE = 2
    DEFINED = 3

    INTERNAL = 1
    EXTERNAL = 2

    STATIC = 1
    AUTOMATIC = 2

    def __init__(self):


        self.tables = []

        self.linkage_type = {}

        self.linkages = {self.INTERNAL: {}, self.EXTERNAL: {}}

        self.def_state = {}

        self.storage = {}

        self.names = {}

        self.new_scope()

    def new_scope(self):
        self.tables.append(self.Tables(dict(), dict()))

    def end_scope(self):
        self.tables.pop()

    def _lookup_raw(self, name):


        for table, _ in self.tables[::-1]:
            if name in table:
                return table[name]

    def lookup_variable(self, identifier):


        ret = self._lookup_raw(identifier.content)

        if ret and isinstance(ret, ILValue):
            return ret
        else:
            descrip = f"use of undeclared identifier '{identifier.content}'"
            raise CompilerError(descrip, identifier.r)

    def lookup_linkage(self, identifier):

        return self.linkage_type.get(self._lookup_raw(identifier.content))

    def add_variable(self, identifier, ctype, defined, linkage, storage):


        name = identifier.content

        if name in self.tables[-1].vars:
            var = self.tables[-1].vars[name]
            if isinstance(var, CType):
                err = f"redeclared type definition '{name}' as variable"
                raise CompilerError(err, identifier.r)
            if defined == self.def_state[var] == self.DEFINED:
                raise CompilerError(f"redefinition of '{name}'", identifier.r)
            if linkage != self.linkage_type.get(var, None):
                err = f"redeclared '{name}' with different linkage"
                raise CompilerError(err, identifier.r)
        elif linkage and name in self.linkages[linkage]:
            var = self.linkages[linkage][name]
        else:
            var = ILValue(ctype)

        if not var.ctype.compatible(ctype):
            err = f"redeclared '{name}' with incompatible type"
            raise CompilerError(err, identifier.r)
        else:
            var.ctype = ctype

        self.tables[-1].vars[name] = var

        if linkage:
            self.linkages[linkage][name] = var
            self.linkage_type[var] = linkage

        self.def_state[var] = max(self.def_state.get(var, 0), defined)

        if not self.storage.get(var, None):
            self.storage[var] = storage

        self.names[var] = name
        return var

    def lookup_struct_union(self, tag):

        for _, structs in self.tables[::-1]:
            if tag in structs: return structs[tag]

    def add_struct_union(self, tag, ctype):

        if tag not in self.tables[-1].structs:
            self.tables[-1].structs[tag] = ctype

        return self.tables[-1].structs[tag]

    def add_typedef(self, identifier, ctype):

        name = identifier.content
        if name in self.tables[-1].vars:
            old_ctype = self.tables[-1].vars[name]
            if isinstance(old_ctype, ILValue):
                err = f"'{name}' redeclared as type definition in same scope"
                raise CompilerError(err, identifier.r)
            elif not old_ctype.compatible(ctype):
                err = f"'{name}' redeclared as incompatible type in same scope"
                raise CompilerError(err, identifier.r)
            else:
                return

        self.tables[-1].vars[name] = ctype

    def lookup_typedef(self, identifier):

        ctype = self._lookup_raw(identifier.content)
        if isinstance(ctype, CType):
            return ctype
        else:
            err = f"use of undeclared type definition '{identifier.content}'"
            raise CompilerError(err, identifier.r)


class Context:


    def __init__(self):
        self.break_label = None
        self.continue_label = None
        self.return_type = None
        self.is_global = False

    def set_global(self, val):
        c = copy(self)
        c.is_global = val
        return c

    def set_break(self, lab):
        c = copy(self)
        c.break_label = lab
        return c

    def set_continue(self, lab):
        c = copy(self)
        c.continue_label = lab
        return c

    def set_return(self, ctype):
        c = copy(self)
        c.return_type = ctype
        return c