# instrsets

A CLI tool to display CPU instruction sets and GPU information on Linux systems.

## Installation

```bash
pip install -e .
```

## Build

### Install in Development Mode (Editable)
```bash
pip install -e .
```

### Build from Source
```bash
# Build a wheel
pip wheel . -w dist
```

### Install from Built Package
```bash
pip install dist/instrsets-1.0.0-py3-none-any.whl
```

## Usage

Show all information:
```bash
instrsets
```

Show only CPU instruction sets:
```bash
instrsets --cpu-only
```

Show only GPU information:
```bash
instrsets --gpu-only
```

Show brief summary:
```bash
instrsets --summary
```

Show detailed information with descriptions:
```bash
instrsets --verbose
```

## Features

- Displays all CPU flags from `/proc/cpuinfo`
- Categorizes instruction sets (MMX, SSE, AVX, AES, BMI, etc.)
- Shows GPU information from lspci
- Summary view for quick overview
- Verbose mode with instruction descriptions
