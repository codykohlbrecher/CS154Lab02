
import pyrtl

### DECLARE WIRE VECTORS, INPUT, MEMBLOCK ###
instr = pyrtl.Input(bitwidth=32, name='instr')
alu_out = pyrtl.WireVector(bitwidth=32, name='alu_out')

rs = pyrtl.WireVector(bitwidth=5, name='rs')
rt = pyrtl.WireVector(bitwidth=5, name='rt')
rd = pyrtl.WireVector(bitwidth=5, name='rd')
sh = pyrtl.WireVector(bitwidth=5, name='sh')
funct = pyrtl.WireVector(bitwidth=6, name='funct')

data0 = pyrtl.WireVector(bitwidth=32, name='data0')
data1 = pyrtl.WireVector(bitwidth=32, name='data1')
result = pyrtl.WireVector(bitwidth=32, name='result')

rf = pyrtl.MemBlock(bitwidth=32, addrwidth=5, name='rf', max_read_ports=2)

### DECODE INSTRUCTION AND RETRIEVE RF DATA ###
rs <<= instr[21:26]

rt <<= instr[16:21]

rd <<= instr[11:16]

sh <<= instr[6:11]

funct <<= instr[0:6]

data0 <<= rf[rs]

data1 <<= rf[rt]

### ADD ALU LOGIC HERE ###
add = data0 + data1
sub = data0 - data1
and_ = data0 & data1
or_ = data0 | data1
xor = data0 ^ data1

sll = pyrtl.shift_left_logical(data1, sh)
srl = pyrtl.shift_right_logical(data1, sh)
sra = pyrtl.shift_right_arithmetic(data1, sh)

sltBit = pyrtl.signed_lt(data0, data1)
slt = pyrtl.select(
    sltBit,
    truecase= pyrtl.Const(1, bitwidth=32),
    falsecase  =pyrtl.Const(0, bitwidth=32)
)

with pyrtl.conditional_assignment:
    with funct == 0b100000:   #add
        result |= add
    with funct == 0b100010:   # sub
        result |= sub
    with funct == 0b100100:   #and
        result |= and_
    with funct == 0b100101:   #or
        result |= or_
    with funct == 0b100110:   #xor
        result |= xor
    with funct == 0b000000:   #sll
        result |= sll
    with funct == 0b000010:   # rl
        result |= srl
    with funct == 0b000011:   #sra
        result |= sra
    with funct == 0b101010:   #slt
        result |= slt
    with pyrtl.otherwise:
        result |= pyrtl.Const(0, bitwidth=32)

alu_out <<= result

### WRITEBACK ###
rf[rd] <<= pyrtl.MemBlock.EnabledWrite(result, rd != 0)
