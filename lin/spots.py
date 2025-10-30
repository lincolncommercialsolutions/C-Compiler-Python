class Spot:



    def __init__(self, detail):

        self.detail = detail

    def asm_str(self, size):




        raise NotImplementedError

    def rbp_offset(self):


        return 0

    def shift(self, chunk, count=None):

        if chunk or count:
            raise NotImplementedError("cannot shift this spot type")
        return self

    def __repr__(self):
        return self.detail

    def __eq__(self, other):
        if self.__class__.__name__ != other.__class__.__name__:
            return False

        return self.detail == other.detail

    def __hash__(self):
        return hash((self.__class__.__name__, self.detail))


class RegSpot(Spot):

    reg_map = {"rax": ["rax", "eax", "ax", "al"],
               "rbx": ["rbx", "ebx", "bx", "bl"],
               "rcx": ["rcx", "ecx", "cx", "cl"],
               "rdx": ["rdx", "edx", "dx", "dl"],
               "rsi": ["rsi", "esi", "si", "sil"],
               "rdi": ["rdi", "edi", "di", "dil"],
               "r8": ["r8", "r8d", "r8w", "r8b"],
               "r9": ["r9", "r9d", "r9w", "r9b"],
               "r10": ["r10", "r10d", "r10w", "r10b"],
               "r11": ["r11", "r11d", "r11w", "r11b"],
               "rbp": ["rbp", "", "", ""],
               "rsp": ["rsp", "", "", ""]}

    def __init__(self, name):

        super().__init__(name)
        self.name = name

    def asm_str(self, size):
        if size == 0 or size == 8:
            i = 0
        elif size == 1:
            i = 3
        elif size == 2:
            i = 2
        elif size == 4:
            i = 1
        else:
            raise NotImplementedError("unexpected register size")

        return self.reg_map[self.name][i]


class MemSpot(Spot):


    size_map = {1: "BYTE PTR ",
                2: "WORD PTR ",
                4: "DWORD PTR ",
                8: "QWORD PTR "}

    def __init__(self, base, offset=0, chunk=0, count=None):
        super().__init__((base, offset, chunk, count))

        self.base = base
        self.offset = offset
        self.chunk = chunk
        self.count = count

    def asm_str(self, size):
        if isinstance(self.base, Spot):
            base_str = self.base.asm_str(0)
        else:
            base_str = self.base

        total_offset = self.offset
        if not self.count:
            total_offset = self.offset + self.chunk

        if total_offset == 0:
            simple = base_str
        elif total_offset > 0:
            simple = f"{base_str}+{total_offset}"
        else:
            simple = f"{base_str}-{-total_offset}"

        if self.count and self.chunk > 0:
            final = f"{simple}+{self.chunk}*{self.count.asm_str(8)}"
        elif self.count and self.chunk < 0:
            final = f"{simple}-{-self.chunk}*{self.count.asm_str(8)}"
        else:
            final = simple

        size_desc = self.size_map.get(size, "")
        return f"{size_desc}[{final}]"

    def rbp_offset(self):
        if self.base == RBP:
            return -self.offset
        else:
            return 0

    def shift(self, chunk, count=None):

        if count and self.count:
            raise NotImplementedError("cannot shift by count")

        if count:
            new_offset = self.offset + self.chunk
            new_chunk = chunk
            new_count = count
        else:
            new_offset = self.offset + chunk
            new_chunk = self.chunk
            new_count = self.count

        return MemSpot(self.base, new_offset, new_chunk, new_count)


class LiteralSpot(Spot):


    def __init__(self, value):
        super().__init__(value)
        self.value = value

    def asm_str(self, size):
        return str(self.value)



RAX = RegSpot("rax")
RCX = RegSpot("rcx")
RDX = RegSpot("rdx")
RSI = RegSpot("rsi")
RDI = RegSpot("rdi")
R8 = RegSpot("r8")
R9 = RegSpot("r9")
R10 = RegSpot("r10")
R11 = RegSpot("r11")

registers = [RAX, RCX, RDX, RSI, RDI, R8, R9, R10, R11]

RBP = RegSpot("rbp")
RSP = RegSpot("rsp")