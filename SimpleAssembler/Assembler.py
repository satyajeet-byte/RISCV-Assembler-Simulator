import sys

def imm(st, n=12):
    sti=int(st)
    ab=abs(sti)
    bst=bin(ab)
    ns=bst[2:]
    nzero=n-len(ns)
    v='0'*nzero
    pv=v+ns
    if sti>=0:
        return pv
    else:
        inv=''
        for ch in pv:
            if ch=='0':
                inv+='1'
            else:
                inv+='0'
        inv=int(inv,2)        
        inv+=1
        inv=bin(inv)
        ninv=inv[2:]
        npv=ninv[len(ninv)-n:]
        return npv 

def imm20(st):
    sti=int(st)
    ab=abs(sti)
    bst=bin(ab)
    ns=bst[2:]
    nzero=20-len(ns)
    v='0'*nzero
    pv=v+ns
    if sti>=0:
        return pv
    else:
        inv=''
        for ch in pv:
            if ch=='0':
                inv+='1'
            else:
                inv+='0'
        inv=int(inv,2)        
        inv+=1
        inv=bin(inv)
        ninv=inv[2:]
        npv=ninv[len(ninv)-20:]
        return npv  

bonus = {'rst':{'funct7':'0000000','func3':'000','opcode':'1111111'}}

rtype={'add':{'funct7':'0000000','func3':'000','opcode':'0110011'},
       'sub':{'funct7':'0100000','func3':'000','opcode':'0110011'},
       'slt':{'funct7':'0000000','func3':'010','opcode':'0110011'},
       'srl':{'funct7':'0000000','func3':'101','opcode':'0110011'},
       'or':{'funct7':'0000000','func3':'110','opcode':'0110011'},
       'and':{'funct7':'0000000','func3':'111','opcode':'0110011'}}

riscv_registers = {
    "x0": "00000", "zero": "00000", "x1": "00001", "ra": "00001", "x2": "00010", "sp": "00010",
    "x3": "00011", "gp": "00011", "x4": "00100", "tp": "00100", "x5": "00101", "t0": "00101",
    "x6": "00110", "t1": "00110", "x7": "00111", "t2": "00111", "x8": "01000", "s0": "01000",
    "fp": "01000", "x9": "01001", "s1": "01001", "x10": "01010", "a0": "01010", "x11": "01011", "a1": "01011",
    "x12": "01100", "a2": "01100", "x13": "01101", "a3": "01101", "x14": "01110", "a4": "01110",
    "x15": "01111", "a5": "01111", "x16": "10000", "a6": "10000", "x17": "10001", "a7": "10001",
    "x18": "10010", "s2": "10010", "x19": "10011", "s3": "10011", "x20": "10100", "s4": "10100",
    "x21": "10101", "s5": "10101", "x22": "10110", "s6": "10110", "x23": "10111", "s7": "10111",
    "x24": "11000", "s8": "11000", "x25": "11001", "s9": "11001", "x26": "11010", "s10": "11010",
    "x27": "11011", "s11": "11011", "x28": "11100", "t3": "11100", "x29": "11101", "t4": "11101",
    "x30": "11110", "t5": "11110", "x31": "11111", "t6": "11111"
}

itype={'lw':{'funct3':'010','opcode':'0000011'},
       'addi':{'funct3':'000','opcode':'0010011'},
       'jalr':{'funct3':'000','opcode':'1100111'}}

btype={'beq':{'funct3':'000','opcode':'1100011'},
       'bne':{'funct3':'001','opcode':'1100011'},
       'blt':{'funct3':'100','opcode':'1100011'}}

if len(sys.argv) < 3:
    sys.exit("Usage: python Assembler.py <assembly_input> <binary_output>")

input_file = sys.argv[1]
output_file = sys.argv[2]

dol = {}
instructions = []
with open(input_file) as source:
    for line_number, line in enumerate(source, 1):
        line = line.partition("#")[0].strip()
        *labels, instruction = line.split(":")
        for label in labels:
            dol[label.strip()] = 4 * len(instructions)
        if instruction.strip():
            instructions.append((line_number, instruction.strip()))

ft = open(output_file, "w")
cino = 0
for line_number, instruction in instructions:
    lt = instruction.split(None, 1)
    if len(lt) < 2:
        sys.exit(f"Line {line_number}: missing operands in '{instruction}'")
    operands = lt[1]
    if "," in operands:
        nl = [operand.strip() for operand in operands.split(",")]
    else:
        nl = operands.split()
    if lt[0] in rtype and len(nl) != 3:
        sys.exit(f"Line {line_number}: {lt[0]} expects three registers in '{instruction}'")

    if lt[0] in bonus:
        ft.write(f"{bonus[lt[0]]['funct7']}{riscv_registers[nl[0]]}{riscv_registers[nl[1]]}{bonus[lt[0]]['func3']}{imm(nl[2], 5)}{bonus[lt[0]]['opcode']}\n")
    
    if lt[0] in rtype:
        v=f"{rtype[lt[0]]['funct7']}{riscv_registers[nl[2]]}{riscv_registers[nl[1]]}{rtype[lt[0]]['func3']}{riscv_registers[nl[0]]}{rtype[lt[0]]['opcode']}\n"
        ft.write(v)
    
    if lt[0] in itype:
        if lt[0]=='lw':
            nlt=nl[1].split("(")
            nlt[1]=nlt[1].rstrip(')')
            immd=None
            if nlt[0] in dol:
                immd=imm(str(dol[nlt[0]]-abs(cino)))
            else:
                immd=imm(nlt[0])    
            v=f"{immd}{riscv_registers[nlt[1]]}{itype[lt[0]]['funct3']}{riscv_registers[nl[0]]}{itype[lt[0]]['opcode']}\n"
            ft.write(v)
        else:
            immd=None
            if nl[2] in dol:
                immd=imm(str(dol[nl[2]]-abs(cino)))
            else:
                immd=imm(nl[2])    
            v=f"{immd}{riscv_registers[nl[1]]}{itype[lt[0]]['funct3']}{riscv_registers[nl[0]]}{itype[lt[0]]['opcode']}\n"
            ft.write(v)
            
    if lt[0]=='sw':
        nlt=nl[1].split("(")
        nlt[1]=nlt[1].rstrip(')')
        ins=lt[0]
        rs2=riscv_registers[nl[0]]
        rs1=riscv_registers[nlt[1]]
        immd=None
        if nlt[0] in dol:
            immd=imm(str(dol[nlt[0]]-abs(cino)))
        else:
            immd=imm(nlt[0])    
        imm115=immd[:7]
        imm40=immd[7:]
        v=f"{imm115}{rs2}{rs1}010{imm40}0100011\n"
        ft.write(v)
      
    if lt[0] in btype:
        immd=None
        if nl[2] in dol:
            immd=imm(str(int((dol[nl[2]]-abs(cino))//2)))
        else:
            immd=imm(str(int(nl[2])//2))
        imm12=immd[0]
        imm105=immd[2:8]
        imm41=immd[-4:]
        imm11=immd[-11]
        rs2=riscv_registers[nl[1]]
        rs1=riscv_registers[nl[0]]
        v=f"{imm12}{imm105}{rs2}{rs1}{btype[lt[0]]['funct3']}{imm41}{imm11}{btype[lt[0]]['opcode']}\n"
        ft.write(v)
    
    if lt[0]=='jal':
        immd=None
        if nl[1] in dol:
            immd=imm20((dol[nl[1]]-abs(cino))//2)
        else:
            immd=imm20(str(int(nl[1])//2))    
        immt20 = immd[0]       
        imm101 = immd[-10:]   
        imm11  = immd[-11]       
        imm1912 = immd[-19:-11]    
        rd=riscv_registers[nl[0]]
        v=f"{immt20}{imm101}{imm11}{imm1912}{rd}1101111\n"
        ft.write(v) 
    
    cino+=4 

