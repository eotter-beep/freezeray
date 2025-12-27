import click


def printliteral(text):
    print(text)


def openfile(filename):
    with open(filename, "r", encoding="utf-8") as file:
        print(file.read())


# YOU control how this key is formed
def make_key(function, syntax):
    return f"{function}{syntax}"


PRINT_KEY = make_key("6D6F76", "mov")
OPEN_KEY = make_key("6D6F766520637075636F756E7420746F2073797374656D206F7574707574", "")

# command -> function
COMMANDS = {
    PRINT_KEY: printliteral,
    OPEN_KEY: openfile,
}

# Map syntax tokens to functions defined in `COMMANDS`.
syntaxdictionary = {
    "()": PRINT_KEY,
    ";": PRINT_KEY,
}

# Map ASM-style opcodes to functions defined in `COMMANDS`.
asmdictionary = {
    "PRINT": PRINT_KEY,
    "OPEN": OPEN_KEY,
}


OPCODES = {
    "PRINT": 0x01,
    "OPEN": 0x02,
}

OPCODE_LOOKUP = {
    0x01: "PRINT",
    0x02: "OPEN",
}

MAGIC = b"RAY1"


def run_ray_file(path):
    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            parts = line.split(" ", 1)
            if len(parts) != 2:
                raise ValueError("Invalid line: " + line)

            command, text = parts
            if command in syntaxdictionary:
                key = syntaxdictionary[command]
            elif command in asmdictionary:
                key = asmdictionary[command]
            else:
                key = command

            func = COMMANDS.get(key)
            if func is None:
                raise ValueError("Unknown command: " + command)

            func(text)


def compile_ray_file(input_path, output_path):
    with open(output_path, "wb") as handle:
        handle.write(MAGIC)
        with open(input_path, "r", encoding="utf-8") as file:
            for lineno, raw_line in enumerate(file, start=1):
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split(" ", 1)
                if len(parts) != 2:
                    raise ValueError("Invalid line: " + raw_line.rstrip())
                command, text = parts
                if command in syntaxdictionary:
                    key = syntaxdictionary[command]
                elif command in asmdictionary:
                    key = asmdictionary[command]
                else:
                    key = command
                if key == PRINT_KEY:
                    opcode_name = "PRINT"
                elif key == OPEN_KEY:
                    opcode_name = "OPEN"
                else:
                    raise ValueError("Unknown command: " + command)
                opcode = OPCODES[opcode_name]
                payload = text.encode("utf-8")
                handle.write(bytes([opcode]))
                handle.write(len(payload).to_bytes(4, "big"))
                handle.write(payload)


def run_bin_file(path):
    with open(path, "rb") as handle:
        magic = handle.read(4)
        if magic != MAGIC:
            raise ValueError("Invalid .bin header")
        while True:
            opcode_byte = handle.read(1)
            if not opcode_byte:
                break
            opcode = opcode_byte[0]
            length_bytes = handle.read(4)
            if len(length_bytes) != 4:
                raise ValueError("Invalid .bin length")
            length = int.from_bytes(length_bytes, "big")
            payload = handle.read(length)
            if len(payload) != length:
                raise ValueError("Invalid .bin payload")
            opcode_name = OPCODE_LOOKUP.get(opcode)
            if opcode_name is None:
                raise ValueError("Unknown opcode: " + str(opcode))
            if opcode_name == "PRINT":
                printliteral(payload.decode("utf-8"))
            elif opcode_name == "OPEN":
                openfile(payload.decode("utf-8"))


@click.group()
def cli():
    pass


@cli.command("run")
@click.argument("path")
def run_command(path):
    run_ray_file(path)


@cli.command("compile")
@click.argument("input_path")
@click.argument("output_path")
def compile_command(input_path, output_path):
    compile_ray_file(input_path, output_path)


@cli.command("run-bin")
@click.argument("token")
def run_bin_command(token):
    prefix = "string::"
    if not token.startswith(prefix):
        raise click.ClickException("Expected argument in form string::<input.bin>")
    run_bin_file(token[len(prefix) :])


if __name__ == "__main__":
    cli()
