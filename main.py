"""Minimum set cover by iterative-deepening decision search.

For each instance the solver first reduces it:

  * subsets that are empty, duplicated, or contained in another subset
    are discarded (a contained subset is never needed for a minimum);
  * an element whose covering subsets are a superset of another
    element's covering subsets is redundant -- covering the second
    element covers it too -- so it leaves the universe that remains to
    be covered (the subset masks are restricted accordingly).

Then, with a greedy cover as the cap, it asks the decision question
"can the rest be covered with d subsets?" for d = lower bound,
lower bound + 1, ...  The first d that answers yes is the optimum;
if none below the greedy cap does, the cap is optimal.

The decision search branches on an uncovered element that appears in
the fewest subsets and tries each of those subsets, largest gain
first, skipping a subset whose gain is contained in an earlier
candidate's gain.  Two lower bounds prune it:

  * packing: uncovered elements no two of which lie in a common subset
    each require a distinct subset;
  * top gains: the d largest gains any subsets can still make on the
    uncovered elements, summed as if they did not overlap, must reach
    the uncovered count.

A table memoises, for each uncovered mask, the greatest d already
shown to be too small, which carries over between deepening rounds.
"""
import os
import sys

sys.setrecursionlimit(10000)


def minimum_cover(width, subsets):
    everything = (1 << width) - 1
    covered_by_any = 0
    for s in subsets:
        covered_by_any |= s
    if covered_by_any != everything:
        return -1
    if everything == 0:
        return 0

    # Discard empty / duplicate / contained subsets.
    pool = sorted({s for s in subsets if s}, key=lambda s: -s.bit_count())
    kept = []
    for s in pool:
        if not any(s & ~bigger == 0 for bigger in kept):
            kept.append(s)
    pool = kept

    # Redundant elements: column[e] = bitmask of subsets containing e.
    # If column[e] is a subset of column[f], covering e covers f.
    column = [0] * width
    for idx, s in enumerate(pool):
        rest = s
        while rest:
            bit = rest & -rest
            column[bit.bit_length() - 1] |= 1 << idx
            rest ^= bit
    needed = everything
    for f in range(width):
        for e in range(width):
            if e == f or not column[e]:
                continue
            if column[e] & ~column[f] == 0 and (column[e] != column[f] or e < f):
                needed &= ~(1 << f)
                break
    pool = list({s & needed for s in pool if s & needed})
    pool.sort(key=lambda s: -s.bit_count())
    kept = []
    for s in pool:
        if not any(s & ~bigger == 0 for bigger in kept):
            kept.append(s)
    pool = kept

    # Per-element subset lists and co-occurrence masks for packing.
    containing = [[] for _ in range(width)]
    together = [0] * width
    biggest = 1
    for idx, s in enumerate(pool):
        if s.bit_count() > biggest:
            biggest = s.bit_count()
        rest = s
        while rest:
            bit = rest & -rest
            e = bit.bit_length() - 1
            containing[e].append(idx)
            together[e] |= s
            rest ^= bit

    def packing(rem):
        count = 0
        while rem:
            bit = rem & -rem
            count += 1
            rem &= ~together[bit.bit_length() - 1]
        return count

    def gains_reach(rem, slots):
        """Can `slots` subsets cover rem, counting gains overlap-free?"""
        tally = [0] * (biggest + 1)
        for s in pool:
            tally[(s & rem).bit_count()] += 1
        reach = 0
        gain = biggest
        while slots > 0 and gain > 0:
            take = tally[gain] if tally[gain] < slots else slots
            reach += take * gain
            slots -= take
            gain -= 1
        return reach >= rem.bit_count()

    # Greedy cap.
    rem = needed
    cap = 0
    while rem:
        choice = max(pool, key=lambda s: (s & rem).bit_count())
        rem &= ~choice
        cap += 1

    start = packing(needed)
    by_size = -(-needed.bit_count() // biggest)
    if by_size > start:
        start = by_size

    too_small = {}

    def can_cover(rem, slots):
        if rem == 0:
            return True
        if slots == 0:
            return False
        known = too_small.get(rem)
        if known is not None and known >= slots:
            return False
        if packing(rem) > slots or not gains_reach(rem, slots):
            if known is None or slots > known:
                too_small[rem] = slots
            return False
        # Rarest uncovered element first.
        options = None
        rest = rem
        while rest:
            bit = rest & -rest
            here = containing[bit.bit_length() - 1]
            if options is None or len(here) < len(options):
                options = here
                if len(here) <= 2:
                    break
            rest ^= bit
        ordered = sorted((pool[i] for i in options),
                           key=lambda s: -(s & rem).bit_count())
        seen_gains = []
        for s in ordered:
            gain_mask = s & rem
            if any(gain_mask & ~earlier == 0 for earlier in seen_gains):
                continue
            seen_gains.append(gain_mask)
            if can_cover(rem & ~s, slots - 1):
                return True
        if known is None or slots > known:
            too_small[rem] = slots
        return False

    for depth in range(start, cap):
        if can_cover(needed, depth):
            return depth
    return cap


def run():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    filename = next((f for f in os.listdir(in_dir) if f.endswith(".in")), "")
    with open(os.path.join(in_dir, filename), "rb") as handle:
        tokens = list(map(int, handle.read().split()))
    lines = []
    if tokens:
        cursor = 1
        for _ in range(tokens[0]):
            width, how_many = tokens[cursor], tokens[cursor + 1]
            cursor += 2
            subsets = []
            for _ in range(how_many):
                size = tokens[cursor]
                cursor += 1
                mask = 0
                for _ in range(size):
                    mask |= 1 << tokens[cursor]
                    cursor += 1
                subsets.append(mask)
            lines.append(str(minimum_cover(width, subsets)))
    target = (filename[:-3] + ".out") if filename else "answer.out"
    with open(os.path.join(out_dir, target), "w") as handle:
        handle.write("\n".join(lines) + ("\n" if lines else ""))


if __name__ == "__main__":
    run()
