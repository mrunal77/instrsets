# CPU & GPU Instruction Set CLI - Specification

## Project Overview
- **Project name**: `instrsets`
- **Type**: Python CLI tool
- **Core functionality**: Display all CPU instruction sets and graphics processor information supported by the system
- **Target users**: Developers, system administrators, hardware enthusiasts

## Functionality Specification

### Core Features

1. **CPU Instruction Sets**
   - Parse `/proc/cpuinfo` to get CPU flags
   - Categorize instruction sets:
     - **MMX**: MMX, MMXEXT, MMX+, 3DNOW, 3DNOWEXT, 3DNOWPREFETCH
     - **SSE**: SSE, SSE2, SSE3, SSSE3, SSE4A, SSE4_1, SSE4_2
     - **AVX**: AVX, AVX2, AVX2_FMA, AVX512 (various variants)
     - **Other**: AES, PCLMUL, RDRAND, RDSEED, SHA, XOP, F16C, FMA, BMI1, BMI2, TBM, LZCNT, POPCNT, HLE, RTM, XSAVE, XSAVEOPT, XSAVEC, XSAVES
   - Display basic CPU info: model name, cores, threads

2. **Graphics/GPU Information**
   - Detect integrated and discrete GPUs via `lspci`
   - Display GPU vendor and model
   - Show GPU driver information if available

3. **User Interface**
   - Clean CLI output with sections
   - Color-coded output (green for supported, dim for categories)
   - Summary view with quick overview

### CLI Options
- `--cpu-only`: Show only CPU instruction sets
- `--gpu-only`: Show only GPU information
- `--summary`: Show brief summary (one-liner)
- `--verbose`: Show detailed information with descriptions

## Acceptance Criteria
1. Successfully detects and displays all CPU flags from /proc/cpuinfo
2. Categorizes instruction sets into logical groups
3. Displays GPU information from lspci
4. Works on Linux systems
5. Handles missing tools gracefully (lspci not found)
6. Provides helpful error messages when /proc/cpuinfo is inaccessible
