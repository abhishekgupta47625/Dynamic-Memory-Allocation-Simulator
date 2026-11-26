import copy
import sys


def validate_int_list(prompt):
    while True:
        raw = input(prompt).strip()
        if not raw:
            print("[Error] Input cannot be empty. Enter space-separated positive integers.")
            continue
        try:
            values = [int(x) for x in raw.split()]
            if any(v <= 0 for v in values):
                print("[Error] All sizes must be strictly greater than 0.")
                continue
            return values
        except ValueError:
            print("[Error] Invalid input. Enter only positive integers separated by spaces.")


def simulate_allocation(blocks, processes, strategy):
    """
    Simulates First Fit, Best Fit, or Worst Fit memory allocation.
    Each block can hold at most one process (Fixed/Static Partitioning model).
    """
    rem_blocks = copy.deepcopy(blocks)
    block_used = [False] * len(blocks)
    allocations = []  # (process_id, proc_size, block_idx, orig_block_size, internal_frag)
    unallocated = []

    for p_idx, p_size in enumerate(processes):
        chosen_idx = -1

        for b_idx, b_size in enumerate(rem_blocks):
            if not block_used[b_idx] and b_size >= p_size:
                if strategy == "First Fit":
                    chosen_idx = b_idx
                    break
                elif strategy == "Best Fit":
                    if chosen_idx == -1 or b_size < rem_blocks[chosen_idx]:
                        chosen_idx = b_idx
                elif strategy == "Worst Fit":
                    if chosen_idx == -1 or b_size > rem_blocks[chosen_idx]:
                        chosen_idx = b_idx

        if chosen_idx != -1:
            orig_size = blocks[chosen_idx]
            int_frag = orig_size - p_size
            block_used[chosen_idx] = True
            rem_blocks[chosen_idx] = int_frag
            allocations.append((f"P{p_idx + 1}", p_size, chosen_idx + 1, orig_size, int_frag))
        else:
            unallocated.append((f"P{p_idx + 1}", p_size))

    total_memory = sum(blocks)
    total_allocated_proc = sum(item[1] for item in allocations)
    internal_frag = sum(item[4] for item in allocations)
    external_frag = sum(blocks[i] for i in range(len(blocks)) if not block_used[i])
    utilization = round((total_allocated_proc / total_memory) * 100, 2)

    return {
        "strategy": strategy,
        "allocations": allocations,
        "unallocated": unallocated,
        "rem_blocks": rem_blocks,
        "block_used": block_used,
        "internal_frag": internal_frag,
        "external_frag": external_frag,
        "utilization": utilization,
    }


def display_result(blocks, result):
    print(f"\n{'=' * 70}")
    print(f"STRATEGY: {result['strategy'].upper()}")
    print(f"{'=' * 70}")
    print(f"{'Process':<10} {'Size':<10} {'Block #':<10} {'Block Size':<12} {'Internal Frag':<15}")
    print("-" * 70)

    for pid, p_size, b_num, b_size, i_frag in result["allocations"]:
        print(f"{pid:<10} {p_size:<10} Block {b_num:<4} {b_size:<12} {i_frag:<15}")

    if result["unallocated"]:
        print("-" * 70)
        for pid, p_size in result["unallocated"]:
            print(f"{pid:<10} {p_size:<10} {'Not Allocated (Insufficient Contiguous Block)'}")

    # Visual ASCII Memory Map
    print("\nMemory Block Map:")
    visual_parts = []
    for i, orig in enumerate(blocks):
        if result["block_used"][i]:
            p_match = next(a for a in result["allocations"] if a[2] == i + 1)
            visual_parts.append(f"[B{i+1}:{p_match[0]}({p_match[1]}/{orig})]")
        else:
            visual_parts.append(f"[B{i+1}:FREE({orig})]")
    print("  " + " -- ".join(visual_parts))

    print("\nSummary Metrics:")
    print(f"  * Allocated Processes   : {len(result['allocations'])} / {len(result['allocations']) + len(result['unallocated'])}")
    print(f"  * Memory Utilization    : {result['utilization']}%")
    print(f"  * Internal Fragmentation: {result['internal_frag']} KB")
    print(f"  * External Fragmentation: {result['external_frag']} KB (Free unallocated blocks)")


def main():
    print("======================================================================")
    print("       OS CAPSTONE: DYNAMIC MEMORY ALLOCATION SIMULATOR")
    print("======================================================================")
    print("1. Run with Standard Sample Data (Recommended for Quick Demo)")
    print("2. Enter Custom Memory Blocks & Process Sizes")
    choice = input("Select option (1 or 2): ").strip()

    if choice == "1":
        blocks = [100, 500, 200, 300, 600]
        processes = [212, 417, 112, 426]
        print(f"\n[Info] Loaded Sample Blocks (KB)   : {blocks}")
        print(f"[Info] Loaded Sample Processes (KB): {processes}")
    elif choice == "2":
        blocks = validate_int_list("\nEnter Memory Block sizes in KB (e.g., 100 500 200 300 600): ")
        processes = validate_int_list("Enter Process sizes in KB (e.g., 212 417 112 426): ")
    else:
        print("[Error] Invalid option. Exiting.")
        sys.exit(1)

    strategies = ["First Fit", "Best Fit", "Worst Fit"]
    all_results = [simulate_allocation(blocks, processes, s) for s in strategies]

    for res in all_results:
        display_result(blocks, res)

    # Final Comparison Table
    print(f"\n{'=' * 70}")
    print("FINAL ALGORITHM COMPARISON")
    print(f"{'=' * 70}")
    print(f"{'Algorithm':<15} {'Allocated':<12} {'Utilization':<15} {'Internal Frag':<15} {'External Frag':<15}")
    print("-" * 70)
    for res in all_results:
        alloc_str = f"{len(res['allocations'])}/{len(processes)}"
        print(
            f"{res['strategy']:<15} {alloc_str:<12} {str(res['utilization']) + '%':<15} "
            f"{str(res['internal_frag']) + ' KB':<15} {str(res['external_frag']) + ' KB':<15}"
        )

    best = max(all_results, key=lambda r: (len(r["allocations"]), r["utilization"]))
    print(f"\n[Recommendation] '{best['strategy']}' performed best with {len(best['allocations'])}/{len(processes)} processes allocated and {best['utilization']}% memory utilization.")


if __name__ == "__main__":
    main()