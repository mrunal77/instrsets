#!/usr/bin/env python3
import argparse
import os
import shutil
import subprocess
import sys

INSTRUCTION_SETS = {
    "MMX": ["mmx", "mmxext", "mmx+", "3dnow", "3dnowext", "3dnowprefetch"],
    "SSE": ["sse", "sse2", "sse3", "ssse3", "sse4a", "sse4_1", "sse4_2"],
    "AVX": ["avx", "avx2", "avx512f", "avx512bw", "avx512cd", "avx512dq", "avx512vl", "avx512er", "avx512ifma", "avx512pf", "avx512vnni", "avx512bf16", "avx512fp16"],
    "FMA": ["fma", "fma4"],
    "AES": ["aes", "pclmulqdq"],
    "BMI": ["bmi", "bmi2"],
    "SHA": ["sha", "sha_ni"],
    "RDRAND": ["rdrand", "rdseed"],
    "XSAVE": ["xsave", "xsaveopt", "xsavec", "xsaves", "xsavec", "xgetbv"],
    "POPCNT": ["popcnt"],
    "LZCNT": ["lzcnt", "abm"],
    "HTT": ["ht", "hypervisor"],
    "OTHER": ["f16c", "xop", "tbm", "hle", "rtm", "invpcid", "prefetchwt1", "clflushopt", "clwb", "wbnoinvd", "rdtscp", "mwaitx", "clzero", "rdpru", "umip", "pku", "ospke", "vaes", "vpclmulqdq", "gfni", "wbnoinvd", "movdiri", "movdir64b", "enqcmd", "rdpid", "sgx", "mdclear", "serialize", "tsxldtrk", "tsxabort", "ibrs", "stibp", "ssbd", "l1d_flush", "msrds", "psfd", "spec_ctrl", "intel_pt", "ssb", "ibs", "ffxser", "nodeid_msr", "topoext", "perfctr_core", "perfctr_nb", "bpflush", "ibs_fetch", "ibs_op", "ibs_xtra", "ibs_dcad_32", "ibs_dcad_64", "ibs_rambank", "ibs_outside", "ibs_op_brn_target", "ibs_op_brn_taken", "ibs_op_return", "ibs_op_mispredict", "ibs_op_recovery", "ibs_dispmem", "ibs_reg_access", "ibs_nrip", "ibs_op_fab_id", "ibs_sample", "ibs_fetch_adv", "ibs_op_adv", "ibs_cct", "ibs_zen", "pdpe1gb", "lahf_lm", "prefetchi", "prefetchw", "prefetchwt1"],
}

INSTRUCTION_DESCRIPTIONS = {
    "mmx": "MultiMedia eXtensions",
    "mmxext": "MMX Extended",
    "sse": "Streaming SIMD Extensions",
    "sse2": "Streaming SIMD Extensions 2",
    "sse3": "Streaming SIMD Extensions 3",
    "ssse3": "Supplemental SSE3",
    "sse4_1": "SSE4.1",
    "sse4_2": "SSE4.2",
    "sse4a": "SSE4A",
    "avx": "Advanced Vector Extensions",
    "avx2": "Advanced Vector Extensions 2",
    "avx512f": "AVX-512 Foundation",
    "avx512bw": "AVX-512 Byte/Word",
    "avx512cd": "AVX-512 Conflict Detection",
    "avx512dq": "AVX-512 Doubleword/Quadword",
    "avx512vl": "AVX-512 Vector Length",
    "fma": "Fused Multiply Add",
    "fma4": "FMA4",
    "aes": "AES Encryption",
    "pclmulqdq": "PCLMULQDQ",
    "bmi": "Bit Manipulation Instructions",
    "bmi2": "BMI2",
    "sha": "SHA Extensions",
    "rdrand": "RDRAND",
    "rdseed": "RDSEED",
    "xsave": "XSAVE",
    "xsaveopt": "XSAVEOPT",
    "popcnt": "Population Count",
    "f16c": "Half-precision Float",
    "xop": "XOP",
    "tbm": "Trailing Bit Manipulation",
    "hle": "Hardware Lock Elision",
    "rtm": "Restricted Transactional Memory",
    "3dnow": "3DNow!",
    "3dnowext": "3DNow! Extended",
    "3dnowprefetch": "3DNow! Prefetch",
}


def get_cpu_info():
    try:
        with open('/proc/cpuinfo', 'r') as f:
            lines = f.readlines()
            info = {'model': 'Unknown', 'cores': 0, 'flags': set(), 'vendor': 'Unknown'}
            for line in lines:
                if line.startswith('model name'):
                    info['model'] = line.split(':')[1].strip()
                elif line.startswith('flags'):
                    info['flags'] = set(line.split(':')[1].strip().split())
                elif line.startswith('processor'):
                    info['cores'] += 1
                elif line.startswith('vendor_id'):
                    info['vendor'] = line.split(':')[1].strip()
            return info
    except Exception as e:
        return {'model': 'Unknown', 'cores': 0, 'flags': set(), 'vendor': 'Unknown', 'error': str(e)}


def get_gpu_info():
    gpus = []
    try:
        if not os.path.exists('/usr/bin/lspci') and not shutil.which('lspci'):
            return [{'type': 'VGA', 'name': 'lspci not found'}]
        
        result = subprocess.run(['lspci'], capture_output=True, text=True)
        for line in result.stdout.split('\n'):
            if 'VGA' in line or '3D' in line:
                colon_idx = line.find(':')
                if colon_idx > 0:
                    gtype = line[:colon_idx].strip()
                    gname = line[colon_idx+1:].strip()
                    gpus.append({'type': gtype, 'name': gname})
    except Exception as e:
        gpus.append({'type': 'VGA', 'name': f'Error: {e}'})
    
    if not gpus:
        gpus.append({'type': 'VGA', 'name': 'No GPU detected'})
    
    return gpus


def categorize_instructions(flags):
    categorized = {}
    for category, items in INSTRUCTION_SETS.items():
        matched = [f for f in flags if f.lower() in items]
        if matched:
            categorized[category] = sorted(matched)
    
    unmatched = [f for f in flags if not any(f.lower() in items for items in INSTRUCTION_SETS.values())]
    if unmatched:
        categorized["OTHER"] = sorted(unmatched)
    
    return categorized


def print_header(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)


def print_cpu(cpu_info, verbose=False):
    print_header("PROCESSOR INFORMATION")
    
    if 'error' in cpu_info:
        print(f"  Error reading CPU info: {cpu_info['error']}")
        return
    
    print(f"  Model:     {cpu_info['model']}")
    print(f"  Vendor:    {cpu_info['vendor']}")
    print(f"  Cores:     {cpu_info['cores']}")
    
    if cpu_info['flags']:
        print(f"\n  Supported Instruction Sets:")
        categorized = categorize_instructions(cpu_info['flags'])
        
        for category, instrs in categorized.items():
            print(f"\n  [{category}]")
            for instr in instrs:
                desc = INSTRUCTION_DESCRIPTIONS.get(instr.lower(), '')
                if verbose and desc:
                    print(f"    {instr:20} - {desc}")
                else:
                    print(f"    {instr}")


def print_gpu(verbose=False):
    print_header("GRAPHICS INFORMATION")
    
    gpus = get_gpu_info()
    for i, gpu in enumerate(gpus, 1):
        print(f"  GPU {i}:")
        print(f"    Type: {gpu['type']}")
        print(f"    Name: {gpu['name']}")
        
        if verbose:
            try:
                result = subprocess.run(['lspci', '-v', '-s', f':{i-1}'], capture_output=True, text=True, stderr=subprocess.DEVNULL)
                if result.stdout:
                    for line in result.stdout.split('\n')[1:4]:
                        if line.strip():
                            print(f"    {line.strip()}")
            except:
                pass


def print_summary(cpu_info):
    flags = cpu_info.get('flags', set())
    
    key_sets = []
    if 'avx512f' in flags:
        key_sets.append('AVX-512')
    elif 'avx2' in flags:
        key_sets.append('AVX2')
    elif 'avx' in flags:
        key_sets.append('AVX')
    
    if 'sse4_2' in flags:
        key_sets.append('SSE4.2')
    elif 'sse4_1' in flags:
        key_sets.append('SSE4.1')
    elif 'sse3' in flags:
        key_sets.append('SSE3')
    elif 'sse2' in flags:
        key_sets.append('SSE2')
    
    if 'aes' in flags:
        key_sets.append('AES')
    if 'rdrand' in flags:
        key_sets.append('RDRAND')
    
    sets_str = ', '.join(key_sets) if key_sets else 'Basic'
    
    gpus = get_gpu_info()
    gpu_names = []
    for gpu in gpus:
        name = gpu.get('name', '')
        if '[' in name and ']' in name:
            start = name.find('[') + 1
            end = name.find(']')
            gpu_names.append(name[start:end])
        elif name:
            gpu_names.append(name.split()[-1])
    gpu_str = ', '.join(gpu_names[:2]) + ('...' if len(gpu_names) > 2 else '')
    
    print(f"CPU: {cpu_info.get('model', 'Unknown')[:40]} | Sets: {sets_str} | GPU: {gpu_str}")


def main():
    parser = argparse.ArgumentParser(
        description='Display CPU instruction sets and GPU information',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('--cpu-only', action='store_true', help='Show only CPU instruction sets')
    parser.add_argument('--gpu-only', action='store_true', help='Show only GPU information')
    parser.add_argument('--summary', action='store_true', help='Show brief summary')
    parser.add_argument('--verbose', '-v', action='store_true', help='Show detailed information with descriptions')
    
    args = parser.parse_args()
    
    cpu_info = get_cpu_info()
    
    if args.summary:
        print_summary(cpu_info)
        return
    
    if args.gpu_only:
        print_gpu(args.verbose)
        return
    
    if args.cpu_only:
        print_cpu(cpu_info, args.verbose)
        return
    
    print_cpu(cpu_info, args.verbose)
    print_gpu(args.verbose)


if __name__ == '__main__':
    main()
