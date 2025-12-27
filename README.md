# Freezeray

Freezeray is a tiny language runner/compiler with a very small instruction set. It supports:

- Plain command keys (the raw combined key string)
- Syntax tokens (like `()` and `;`) mapped to commands
- ASM-style opcodes (like `PRINT` and `OPEN`)
- Compiling `.ray` source into a `.bin` format and running the binary

## Syntax

Each non-empty line in a `.ray` file is:

```
<command> <text>
```

Lines starting with `#` are ignored.

### Commands

Commands resolve in this order:

1. Syntax tokens via `syntaxdictionary`
2. ASM opcodes via `asmdictionary`
3. Raw command key in `COMMANDS`

### Current mappings

- Syntax tokens:
  - `()` -> PRINT
  - `;` -> PRINT
- ASM opcodes:
  - `PRINT` -> print text
  - `OPEN` -> print contents of a file

## Compile format

Compiled `.bin` files use this binary layout:

- Magic: 4 bytes `RAY1`
- Then repeated instructions:
  - 1 byte opcode
  - 4 bytes big-endian payload length
  - N bytes UTF-8 payload

Opcodes:

- `0x01` = PRINT (payload is text)
- `0x02` = OPEN (payload is filename)

## Usage

Run `.ray` source:

```
python -m freezeray run program.ray
```

Compile to `.bin`:

```
python -m freezeray compile program.ray program.bin
```

Run `.bin` (intentionally strict format):

```
python -m freezeray run-bin string::program.bin
```

## Example

`example.ray`:

```
PRINT Hello from ASM
() Hello from syntax token
6D6F76mov Hello from raw command key
```

