import lin.token_kinds as token_kinds


class DeclNode:

    pass


class Root(DeclNode):


    def __init__(self, specs, decls, inits=None):
        self.specs = specs
        self.decls = decls

        if inits:
            self.inits = inits
        else:
            self.inits = [None] * len(self.decls)

        super().__init__()


class Pointer(DeclNode):

    def __init__(self, child, const):

        self.child = child
        self.const = const
        super().__init__()


class Array(DeclNode):



    def __init__(self, n, child):
        self.n = n
        self.child = child
        super().__init__()


class Function(DeclNode):


    def __init__(self, args, child):
        self.args = args
        self.child = child
        super().__init__()


class Identifier(DeclNode):


    def __init__(self, identifier):
        self.identifier = identifier
        super().__init__()


class _StructUnion(DeclNode):


    def __init__(self, tag, members, r):
        self.tag = tag
        self.members = members

        self.r = r

        super().__init__()


class Struct(_StructUnion):

    def __init__(self, tag, members, r):
        self.kind = token_kinds.struct_kw
        super().__init__(tag, members, r)


class Union(_StructUnion):

    def __init__(self, tag, members, r):
        self.kind = token_kinds.union_kw
        super().__init__(tag, members, r)