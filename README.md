# RISC-V Assembler and Simulator

This Computer Organization (CSE112) assignment uses Python to show how a processor runs a program written in a subset of RISC-V assembly. It follows the program through two stages.

- **Assembler:** Reads the source twice. The first pass records the address of each label. The second encodes instructions, registers, and immediate values into 32-bit machine code, resolving branch and jump labels into offsets.
- **Simulator:** Fetches each encoded instruction at the program counter, decodes it, and updates the registers, memory, or program counter as the instruction requires. It records the program counter and registers after each step and writes the final data-memory dump.

For example, the assembler turns `addi x1,x0,5` into `00000000010100000000000010010011`. When the simulator executes it at address 0, it adds 5 to the value in the zero register. The first trace row then shows `x1 = 5` and the program counter at address 4.

## Quick start

The commands below use Windows PowerShell, Git, and Python 3. The automated grader invokes Python using the command `python3`. Both programs use the Python standard library.

```powershell
git clone https://github.com/satyajeet-byte/RISCV-Assembler-Simulator.git
cd RISCV-Assembler-Simulator
python3 --version
```

From the repository root, assemble the included sample and run the resulting binary through the simulator:

```powershell
python3 .\SimpleAssembler\Assembler.py .\automatedTesting\tests\assembly\simpleBin\test_case.asm .\program.bin
python3 .\SimpleSimulator\Simulator.py .\program.bin .\trace.txt
```

Inspect the first instruction and trace row:

```powershell
Get-Content .\program.bin -TotalCount 1
Get-Content .\trace.txt -TotalCount 1
```

Each line of `program.bin` contains one instruction as 32 binary digits. Each instruction row in `trace.txt` starts with the program counter after execution, followed by registers `x0` through `x31` in order. At the virtual halt (`beq zero,zero,0`), the trace records the halt instruction’s address. The final rows show memory addresses and their values.

## Repository layout

| Path | Contents |
| --- | --- |
| `SimpleAssembler/` | Assembler source and sample machine-code output |
| `SimpleSimulator/` | Simulator source and sample execution trace |
| `automatedTesting/src/` | Assignment grader and result reporting |
| `automatedTesting/tests/` | Assembly programs, binary inputs, expected outputs, and grader-generated files |

## Run the automated tests

Start in the repository root. The grader resolves test paths relative to the `automatedTesting` directory.

```powershell
cd .\automatedTesting
python3 .\src\main.py --windows --verbose
```

To run one component at a time:

```powershell
# Assembler only
python3 .\src\main.py --windows --no-sim --verbose

# Simulator only
python3 .\src\main.py --windows --no-asm --verbose
```

### Recorded results

| Component | Tests passed | Marks |
| --- | ---: | ---: |
| Assembler | 4 / 4 | 0.8 / 0.8 |
| Simulator | 11 / 13 | 4.23 / 5 |

The simulator traces differed from the supplied references for `hard_2.txt` and `hard_4.txt`. These files are in the grader’s `simple` input directory, so their results appear under **Simple**. The separate **Hard** suites contain zero test cases.
