
#!/usr/bin/env python3
"""Hack Assembler: .asm to .hack
K = 60
Extra Feature: Save labels and variables in symbols.txt
"""

import sys
import re

K = 60

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2,
    "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576
}

PREDEFINED.update({f"R{i}": i for i in range(16)})

COMP = {
    "0": "101010", "1": "111111", "-1": "111010",
    "D": "001100", "A": "110000",
    "!D": "001101", "!A": "110001",
    "-D": "001111", "-A": "110011",
    "D+1": "011111", "A+1": "110111",
    "D-1": "001110", "A-1": "110010",
    "D+A": "000010", "D-A": "010011",
    "A-D": "000111", "D&A": "000000",
    "D|A": "010101",
    "A+D": "000010", "A&D": "000000",
    "A|D": "010101"
}

JUMP = {
    "": "000", "JGT": "001", "JEQ": "010",
    "JGE": "011", "JLT": "100", "JNE": "101",
    "JLE": "110", "JMP": "111"
}

SYMBOL_RE = re.compile(r"^[A-Za-z_.$:][A-Za-z0-9_.$:]*$")


def dest_bits(dest):
    if any(c not in "ADM" for c in dest):
        raise ValueError("Invalid destination")

    if len(set(dest)) != len(dest):
        raise ValueError("Invalid destination")

    return (
        ("1" if "A" in dest else "0") +
        ("1" if "D" in dest else "0") +
        ("1" if "M" in dest else "0")
    )


def c_instruction(line):
    dest, comp, jump = "", line, ""

    if "=" in comp:
        dest, comp = comp.split("=", 1)

    if ";" in comp:
        comp, jump = comp.split(";", 1)

    a = "1" if "M" in comp else "0"
    key = comp.replace("M", "A")

    if key not in COMP:
        raise ValueError("Invalid computation")

    if jump not in JUMP:
        raise ValueError("Invalid jump")

    return "111" + a + COMP[key] + dest_bits(dest) + JUMP[jump]


def assemble(path):

    symbols = dict(PREDEFINED)
    code = []
    rom = 0

    # First Pass
    with open(path, "r") as file:
        lines = file.readlines()

    for line_no, raw in enumerate(lines, 1):

        line = raw.split("//")[0].strip()
        line = "".join(line.split())

        if not line:
            continue

        if line.startswith("("):

            if not line.endswith(")"):
                raise ValueError(
                    f"Line {line_no}: Invalid label"
                )

            name = line[1:-1]

            if not SYMBOL_RE.match(name):
                raise ValueError(
                    f"Line {line_no}: Invalid label"
                )

            if name in symbols:
                raise ValueError(
                    f"Line {line_no}: Duplicate label or predefined symbol"
                )

            symbols[name] = rom

        else:
            code.append((line_no, line))
            rom += 1

    # Second Pass
    next_var = 16
    output = []

    for line_no, line in code:

        try:
            if line.startswith("@"):

                symbol = line[1:]

                if symbol.isdigit():
                    value = int(symbol)

                    if value > 32767:
                        raise ValueError("Address too large")

                elif SYMBOL_RE.match(symbol):

                    if symbol not in symbols:
                        symbols[symbol] = next_var
                        next_var += 1

                    value = symbols[symbol]

                else:
                    raise ValueError("Invalid A-instruction")

                output.append(format(value, "016b"))

            else:
                output.append(c_instruction(line))

        except ValueError as error:
            print(f"Line {line_no}: {error}")
            sys.exit(1)

    # Write .hack file
    hack_file = path.rsplit(".", 1)[0] + ".hack"

    with open(hack_file, "w") as file:
        file.write("\n".join(output) + "\n")

    # Extra Feature: Save symbols in symbols.txt
    with open("symbols.txt", "w") as file:

        file.write("SYMBOL\tADDRESS\n")
        file.write("----------------\n")

        for name, address in sorted(symbols.items()):
            file.write(f"{name}\t{address}\n")

    print("Assembly successful!")
    print(f"Output file: {hack_file}")
    print(f"Instructions: {len(output)}")
    print("Symbols saved in symbols.txt")


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage: python assembler.py Prog.asm")
        sys.exit(1)

    assemble(sys.argv[1])
