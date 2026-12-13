import sys

#sp = 380 (assumed as 0 / 10 test case passed)
Registers = {
    "zero": ["00000", 0], "ra": ["00001", 0], "sp": ["00010", 380], "gp": ["00011", 0],
    "tp": ["00100", 0], "t0": ["00101", 0], "t1": ["00110", 0], "t2": ["00111", 0],
    "s0": ["01000", 0], "s1": ["01001", 0], "a0": ["01010", 0], "a1": ["01011", 0],
    "a2": ["01100", 0], "a3": ["01101", 0], "a4": ["01110", 0], "a5": ["01111", 0],
    "a6": ["10000", 0], "a7": ["10001", 0], "s2": ["10010", 0], "s3": ["10011", 0],
    "s4": ["10100", 0], "s5": ["10101", 0], "s6": ["10110", 0], "s7": ["10111", 0],
    "s8": ["11000", 0], "s9": ["11001", 0], "s10": ["11010", 0], "s11": ["11011", 0],
    "t3": ["11100", 0], "t4": ["11101", 0], "t5": ["11110", 0], "t6": ["11111", 0]
    }

Data_Memory = {
    "0x00010000": 0, "0x00010004": 0, "0x00010008": 0, "0x0001000C": 0,
    "0x00010010": 0, "0x00010014": 0, "0x00010018": 0, "0x0001001C": 0,
    "0x00010020": 0, "0x00010024": 0, "0x00010028": 0, "0x0001002C": 0,
    "0x00010030": 0, "0x00010034": 0, "0x00010038": 0, "0x0001003C": 0,
    "0x00010040": 0, "0x00010044": 0, "0x00010048": 0, "0x0001004C": 0,
    "0x00010050": 0, "0x00010054": 0, "0x00010058": 0, "0x0001005C": 0,
    "0x00010060": 0, "0x00010064": 0, "0x00010068": 0, "0x0001006C": 0,
    "0x00010070": 0, "0x00010074": 0, "0x00010078": 0, "0x0001007C": 0
    }

def twos_complement(binary_str):
    length = len(binary_str)
    num = int(binary_str, 2)
    if binary_str[0] == '1':
        return num - (2 * (2 ** (length - 1)))
    return num

def sext(bits, n=32):
    extend_char = '1' if bits[0] == '1' else '0'
    while len(bits) < n:
        bits = extend_char + bits
    return bits

def getregval(reg_bits):
    for (bits, val) in Registers.values():
        if bits == reg_bits:
            return val
    return 0

def setregval(reg_bits, value):
    for reg_name, (bits, val) in Registers.items():
        if bits == reg_bits:
            Registers[reg_name][1] = value & 0xFFFFFFFF
            break

def getimmval(imm_bits):
    if imm_bits[0] == '1':
        return twos_complement(sext(imm_bits))
    return int(imm_bits, 2)

def execute(instruction, pc):
    opcode = instruction[25:]
    funct3 = instruction[17:20]
    funct7 = instruction[:7]
    rs1 = instruction[12:17]
    rs2 = instruction[7:12]
    rd = instruction[20:25]
    
    #for rst (BONUS) funct7 = 0000000  | rs2 = 00000  | rs1 = 00000  | funct3 = 000 | rd = 00000  | opcode = 1111111
    if opcode == "1111111" and funct3 == "000" and funct7 == "0000000":
        for reg_name in Registers:
            if reg_name != "zero": 
                Registers[reg_name][1] = 0
        return pc + 4
    
    elif opcode == "0110011":  #R-Type
        val1 = getregval(rs1)
        val2 = getregval(rs2)
        
        if funct3 == "000":
            if funct7 == "0000000":  #ADD
                setregval(rd, val1 + val2)
            elif funct7 == "0100000":  #SUB
                setregval(rd, val1 - val2)
            elif funct7 == "0000001": #MUL BONUS
                setregval(rd, val1 * val2)
        elif funct3 == "010":  #SLT
            setregval(rd, 1 if val1 < val2 else 0)
        elif funct3 == "101":  #SRL
            setregval(rd, val1 >> (val2 & 0x1F))
        elif funct3 == "110":  #OR
            setregval(rd, val1 | val2)
        elif funct3 == "111":  #AND
            setregval(rd, val1 & val2)
        pc += 4
        
    elif opcode == "0010011":  #I-Type - ADDI
        imm = getimmval(instruction[:12])
        setregval(rd, getregval(rs1) + imm)
        pc += 4
        
    elif opcode == "0000011":  #lw
        imm = getimmval(instruction[:12])
        address = getregval(rs1) + imm
        hex_addr = f"0x{address:08X}"
        setregval(rd, Data_Memory.get(hex_addr, 0))
        pc += 4
        
    elif opcode == "0100011":  #sw
        imm = getimmval(instruction[:7] + instruction[20:25])
        address = getregval(rs1) + imm
        hex_addr = f"0x{address:08X}"
        Data_Memory[hex_addr] = getregval(rs2)
        pc += 4
        
    elif opcode == "1100011":  #B-Type
        imm = getimmval(instruction[0] + instruction[24] + instruction[1:7] + instruction[20:24] + "0")
        val1 = getregval(rs1)
        val2 = getregval(rs2)
        
        branch = False
        if funct3 == "000":  #BEQ
            branch = (val1 == val2)
        elif funct3 == "001":  #BNE
            branch = (val1 != val2)
            
        pc = pc + imm if branch else pc + 4
        
    elif opcode == "1101111":  #JAL
        imm = getimmval(instruction[0] + instruction[12:20] + instruction[11] + instruction[1:11] + "0")
        setregval(rd, pc + 4)
        pc = pc + imm
        
    elif opcode == "1100111":  #JALR
        imm = getimmval(instruction[:12])
        setregval(rd, pc + 4)
        pc = (getregval(rs1) + imm) & ~1
        
    Registers["zero"][1] = 0
    
    return pc

R = {
    0: "zero", 1: "ra", 2: "sp", 3: "gp", 4: "tp", 5: "t0", 6: "t1", 7: "t2",
    8: "s0", 9: "s1", 10: "a0", 11: "a1", 12: "a2", 13: "a3", 14: "a4", 15: "a5",
    16: "a6", 17: "a7", 18: "s2", 19: "s3", 20: "s4", 21: "s5", 22: "s6", 23: "s7",
    24: "s8", 25: "s9", 26: "s10", 27: "s11", 28: "t3", 29: "t4", 30: "t5", 31: "t6"
    }  

def registeroutput(pc, Registers):
    result = [f"0b{pc & 0xFFFFFFFF:032b}"]
    for i in range(32):
        reg_name = R[i]
        value = Registers[reg_name][1]
        result.append(f"0b{value & 0xFFFFFFFF:032b}")
    return " ".join(result)

input_file = sys.argv[1]
output_file = sys.argv[2]

# input_file = "C:\\Users\\Satyajeet Singh\\OneDrive\\Desktop\\final_valuation_framework_mar30_2025_students_v5\\BONUS TEST CASES\\assembler_output.txt"
# output_file = "simulator_output.txt"

with open(input_file, 'r') as f:
    instructions = [line.strip() for line in f if line.strip()]

pc = 0
instruction_list = {}
for i in range(len(instructions)):
    instruction_list[i*4] = instructions[i]

with open(output_file, 'w') as f:
    while pc in instruction_list:
        instruction = instruction_list[pc]
        
        if instruction == "00000000000000000000000001100011":  # HALT BONUS
            f.write(registeroutput(pc, Registers) + "\n")
            break
        
        pc = execute(instruction, pc)
        f.write(registeroutput(pc, Registers) + "\n")

    for addr in sorted(Data_Memory.keys()):
        if addr.startswith("0x000100"):
            value = Data_Memory[addr]
            f.write(f"{addr}:0b{value & 0xFFFFFFFF:032b}\n")
