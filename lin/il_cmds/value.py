import lin.asm_cmds as asm_cmds
import lin.ctypes as ctypes
import lin.spots as spots
from lin.il_cmds.base import ILCommand
from lin.spots import RegSpot, MemSpot, LiteralSpot


class _ValueCmd(ILCommand):

    def move_data(self, target_spot, start_spot, size, reg, asm_code):


        shift = 0
        while shift < size:
            reg_size = self._reg_size(size - shift)
            start_spot = start_spot.shift(shift)
            target_spot = target_spot.shift(shift)

            if isinstance(start_spot, LiteralSpot):
                reg = start_spot
            elif reg != start_spot:
                asm_code.add(asm_cmds.Mov(reg, start_spot, reg_size))

            if reg != target_spot:
                asm_code.add(asm_cmds.Mov(target_spot, reg, reg_size))

            shift += reg_size

    def _reg_size(self, size):
        reg_sizes = [8, 4, 2, 1]
        for reg_size in reg_sizes:
            if size >= reg_size:
                return reg_size


class LoadArg(ILCommand):





    arg_regs = [spots.RDI, spots.RSI, spots.RDX, spots.RCX, spots.R8, spots.R9]

    def __init__(self, output, arg_num):
        self.output = output
        self.arg_reg = self.arg_regs[arg_num]

    def inputs(self):
        return []

    def outputs(self):
        return [self.output]

    def clobber(self):
        return [self.arg_reg]

    def abs_spot_pref(self):
        return {self.output: [self.arg_reg]}

    def make_asm(self, spotmap, home_spots, get_reg, asm_code):
        if spotmap[self.output] == self.arg_reg:
            return
        else:
            asm_code.add(asm_cmds.Mov(
                spotmap[self.output], self.arg_reg, self.output.ctype.size))


class Set(_ValueCmd):


    def __init__(self, output, arg):
        self.output = output
        self.arg = arg

    def inputs(self):
        return [self.arg]

    def outputs(self):
        return [self.output]

    def rel_spot_pref(self):
        if self.output.ctype.weak_compat(ctypes.bool_t):
            return {}
        else:
            return {self.output: [self.arg]}

    def rel_spot_conf(self):
        if self.output.ctype.weak_compat(ctypes.bool_t):
            return {self.output: [self.arg]}
        else:
            return {}

    def make_asm(self, spotmap, home_spots, get_reg, asm_code):
        if self.output.ctype.weak_compat(ctypes.bool_t):
            return self._set_bool(spotmap, get_reg, asm_code)

        elif isinstance(spotmap[self.arg], LiteralSpot):
            out_spot = spotmap[self.output]
            arg_spot = spotmap[self.arg]
            size = self.output.ctype.size
            asm_code.add(asm_cmds.Mov(out_spot, arg_spot, size))

        elif self.output.ctype.size <= self.arg.ctype.size:
            if spotmap[self.output] == spotmap[self.arg]:
                return

            if isinstance(spotmap[self.output], RegSpot):
                r = spotmap[self.output]
            elif isinstance(spotmap[self.arg], RegSpot):
                r = spotmap[self.arg]
            else:
                r = get_reg()

            self.move_data(spotmap[self.output], spotmap[self.arg],
                           self.output.ctype.size, r, asm_code)

        else:
            r = get_reg([spotmap[self.output], spotmap[self.arg]])

            if self.arg.ctype.signed:
                asm_code.add(asm_cmds.Movsx(r, spotmap[self.arg],
                                            self.output.ctype.size,
                                            self.arg.ctype.size))
            elif self.arg.ctype.size == 4:
                asm_code.add(asm_cmds.Mov(r, spotmap[self.arg], 4))
            else:
                asm_code.add(asm_cmds.Movzx(r, spotmap[self.arg],
                                            self.output.ctype.size,
                                            self.arg.ctype.size))

            if r != spotmap[self.output]:
                asm_code.add(asm_cmds.Mov(spotmap[self.output],
                                          r, self.output.ctype.size))

    def _set_bool(self, spotmap, get_reg, asm_code):

        if (isinstance(spotmap[self.arg], LiteralSpot)
              or spotmap[self.arg] == spotmap[self.output]):
            r = get_reg([], [spotmap[self.output]])
            asm_code.add(
                asm_cmds.Mov(r, spotmap[self.arg], self.arg.ctype.size))
            arg_spot = r
        else:
            arg_spot = spotmap[self.arg]

        label = asm_code.get_label()
        output_spot = spotmap[self.output]

        zero = LiteralSpot("0")
        one = LiteralSpot("1")

        asm_code.add(asm_cmds.Mov(output_spot, zero, self.output.ctype.size))
        asm_code.add(asm_cmds.Cmp(arg_spot, zero, self.arg.ctype.size))
        asm_code.add(asm_cmds.Je(label))
        asm_code.add(asm_cmds.Mov(output_spot, one, self.output.ctype.size))
        asm_code.add(asm_cmds.Label(label))


class AddrOf(ILCommand):



    def __init__(self, output, var):
        self.output = output
        self.var = var

    def inputs(self):
        return [self.var]

    def outputs(self):
        return [self.output]

    def references(self):
        return {self.output: [self.var]}

    def make_asm(self, spotmap, home_spots, get_reg, asm_code):
        r = get_reg([spotmap[self.output]])
        asm_code.add(asm_cmds.Lea(r, home_spots[self.var]))

        if r != spotmap[self.output]:
            size = self.output.ctype.size
            asm_code.add(asm_cmds.Mov(spotmap[self.output], r, size))


class ReadAt(_ValueCmd):



    def __init__(self, output, addr):
        self.output = output
        self.addr = addr

    def inputs(self):
        return [self.addr]

    def outputs(self):
        return [self.output]

    def indir_read(self):
        return [self.addr]

    def make_asm(self, spotmap, home_spots, get_reg, asm_code):
        addr_spot = spotmap[self.addr]
        output_spot = spotmap[self.output]

        if isinstance(addr_spot, RegSpot):
            addr_r = addr_spot
        else:
            addr_r = get_reg([], [output_spot])
            asm_code.add(asm_cmds.Mov(addr_r, addr_spot, 8))

        indir_spot = MemSpot(addr_r)
        if isinstance(output_spot, RegSpot):
            temp_reg = output_spot
        else:
            temp_reg = get_reg([], [addr_r])

        self.move_data(output_spot, indir_spot, self.output.ctype.size,
                       temp_reg, asm_code)


class SetAt(_ValueCmd):



    def __init__(self, addr, val):
        self.addr = addr
        self.val = val

    def inputs(self):
        return [self.addr, self.val]

    def outputs(self):
        return []

    def indir_write(self):
        return [self.addr]

    def make_asm(self, spotmap, home_spots, get_reg, asm_code):
        addr_spot = spotmap[self.addr]
        value_spot = spotmap[self.val]

        if isinstance(addr_spot, RegSpot):
            addr_r = addr_spot
        else:
            addr_r = get_reg([], [value_spot])
            asm_code.add(asm_cmds.Mov(addr_r, addr_spot, 8))

        indir_spot = MemSpot(addr_r)
        if isinstance(value_spot, RegSpot):
            temp_reg = value_spot
        else:
            temp_reg = get_reg([], [addr_r])

        self.move_data(indir_spot, value_spot, self.val.ctype.size,
                       temp_reg, asm_code)


class _RelCommand(_ValueCmd):

    def __init__(self, val, base, chunk, count):
        self.val = val
        self.base = base
        self.chunk = chunk
        self.count = count

        self._used_regs = []

    def get_rel_spot(self, spotmap, get_reg, asm_code):

        if not self.count:
            return spotmap[self.base].shift(self.chunk)

        if (isinstance(spotmap[self.count], LiteralSpot)
             or isinstance(spotmap[self.count], RegSpot)):
            return spotmap[self.base].shift(self.chunk, spotmap[self.count])

        r = get_reg([], [spotmap[self.val]] + self._used_regs)
        self._used_regs.append(r)

        count_size = self.count.ctype.size
        asm_code.add(asm_cmds.Mov(r, spotmap[self.count], count_size))

        return spotmap[self.base].shift(self.chunk, r)

    def get_reg_spot(self, reg_val, spotmap, get_reg):

        if (isinstance(spotmap[reg_val], LiteralSpot)
             or isinstance(spotmap[reg_val], RegSpot)):
            return spotmap[reg_val]

        val_spot = get_reg([], [spotmap[self.count]] + self._used_regs)
        self._used_regs.append(val_spot)
        return val_spot


class SetRel(_RelCommand):









    def __init__(self, val, base, chunk=0, count=None):
        super().__init__(val, base, chunk, count)
        self.val = val

    def inputs(self):
        if self.count:
            return [self.val, self.base, self.count]
        else:
            return [self.base, self.val]

    def outputs(self):
        return []

    def references(self):
        return {None: [self.base]}

    def make_asm(self, spotmap, home_spots, get_reg, asm_code):
        if not isinstance(spotmap[self.base], MemSpot):
            raise NotImplementedError("expected base in memory spot")

        rel_spot = self.get_rel_spot(spotmap, get_reg, asm_code)
        reg = self.get_reg_spot(self.val, spotmap, get_reg)

        val_size = self.val.ctype.size
        self.move_data(rel_spot, spotmap[self.val], val_size, reg, asm_code)


class AddrRel(_RelCommand):


    def __init__(self, output, base, chunk=0, count=None):
        super().__init__(output, base, chunk, count)
        self.output = output

    def inputs(self):
        return [self.base, self.count] if self.count else [self.base]

    def outputs(self):
        return [self.output]

    def references(self):
        return {self.output: [self.base]}

    def make_asm(self, spotmap, home_spots, get_reg, asm_code):
        if not isinstance(spotmap[self.base], MemSpot):
            raise NotImplementedError("expected base in memory spot")

        rel_spot = self.get_rel_spot(spotmap, get_reg, asm_code)
        out_spot = self.get_reg_spot(self.output, spotmap, get_reg)
        asm_code.add(asm_cmds.Lea(out_spot, rel_spot))

        if out_spot != spotmap[self.output]:
            asm_code.add(asm_cmds.Mov(spotmap[self.output], out_spot, 8))


class ReadRel(_RelCommand):



    def __init__(self, output, base, chunk=0, count=None):
        super().__init__(output, base, chunk, count)
        self.output = output

    def inputs(self):
        return [self.base, self.count] if self.count else [self.base]

    def outputs(self):
        return [self.output]

    def references(self):
        return {None: [self.base]}

    def make_asm(self, spotmap, home_spots, get_reg, asm_code):
        if not isinstance(spotmap[self.base], MemSpot):
            raise NotImplementedError("expected base in memory spot")

        rel_spot = self.get_rel_spot(spotmap, get_reg, asm_code)
        reg = self.get_reg_spot(self.output, spotmap, get_reg)

        out_size = self.output.ctype.size
        self.move_data(spotmap[self.output], rel_spot, out_size, reg, asm_code)