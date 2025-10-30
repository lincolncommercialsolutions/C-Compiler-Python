import lin.ctypes as ctypes
from lin.spots import LiteralSpot


class ILCommand:

    def inputs(self):
        raise NotImplementedError

    def outputs(self):

        raise NotImplementedError

    def clobber(self):

        return []

    def rel_spot_conf(self):

        return {}

    def abs_spot_conf(self):

        return {}

    def rel_spot_pref(self):

        return {}

    def abs_spot_pref(self):

        return {}

    def references(self):


        return {}

    def indir_write(self):

        return []

    def indir_read(self):

        return []

    def label_name(self):
        return None

    def targets(self):
        return []

    def make_asm(self, spotmap, home_spots, get_reg, asm_code):




        raise NotImplementedError

    def _is_imm(self, spot):
        return isinstance(spot, LiteralSpot)

    def _is_imm8(self, spot):
        return self._is_imm(spot) and int(spot.detail) < ctypes.unsig_char_max

    def _is_imm64(self, spot):
        return (isinstance(spot, LiteralSpot)
                and (int(spot.detail) > ctypes.int_max
                     or int(spot.detail) < ctypes.int_min))