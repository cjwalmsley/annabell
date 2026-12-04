#!/usr/bin/env python3
"""Condense an ANNABELL monitor log (log.txt) into one line per system update.

Usage: python3 condense_trace.py log.txt START_LINE END_LINE > out.txt

Each monitor block (between dashed lines) becomes a single row:
  StActI | WkPhB | WGB | OutPhB | next action
Lines that are not part of a block (user input, mode changes) are echoed.
"""
import re
import sys


def strip_buf(s):
    # collapse '---' placeholders
    return " ".join(w for w in s.split() if w != "---") or "(empty)"


def main():
    path, start, end = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()[start - 1:end]
    block, in_block, step = {}, False, 0
    print(f"{'#':>4} {'StActI':>6} | {'WkPhB':<28} | {'WGB':<10} | {'OutPhB':<8} | action")
    for ln in lines:
        ln = ln.rstrip("\r")
        if ln.startswith("-----"):
            if in_block and block:
                step += 1
                act = block.get("Next elaboration action") or block.get("Next acquisition action", "")
                print(f"{step:>4} {block.get('StActI', ''):>6} | {strip_buf(block.get('WkPhB', '')):<28} | "
                      f"{strip_buf(block.get('WGB', '')):<10} | {strip_buf(block.get('OutPhB', '')):<8} | {act}")
                block = {}
                in_block = False
            else:
                in_block = True
            continue
        m = re.match(r"^([A-Za-z ]+?):\s*(.*)$", ln)
        if in_block and m:
            block[m.group(1).strip()] = m.group(2).strip()
        elif ln.strip() and not in_block:
            print(f"     >>> {ln.strip()}")


if __name__ == "__main__":
    main()
