# wbide-fast

A 3-byte patch that cuts the boot-time drive detection of the Winbond
W83759A and W83759AF (any revision) IDE DOS driver (`WBIDE.EXE` v2.06-01) from 12+ seconds 
to about 1 second.

Tested on an Edom International 486VL3 (MV026 rev. C) motherboard with a Winbond VLB W83759AF
(revision B) multi-I/O card and a CF card as the only drive (primary master).

## The problem

The driver uses busy-wait timeouts based on the refresh bit (port 61h, bit 4,
about 15 µs per toggle) while probing for drives. With only one drive
attached, two of these timeouts run to their full length on every boot:

1. **Empty secondary channel (170h), about 4 s.** The driver waits for status
   `50h` (ready). An empty channel reads `FFh`, so the wait of
   16 × 4 × 4096 ticks always expires. This is the "about 4 secs" on screen.
2. **Absent primary slave, about 8 s.** With no slave, the master answers
   status `00h` for the slave. The driver treats `00h` as "possibly present",
   sends IDENTIFY anyway and waits 8 × 65536 ticks for an interrupt that
   never comes.

`DEVICE.LOG` does not help: only `INSTALL.EXE` reads it, the driver never does.

## The patch

| File offset | Old | New | Effect |
|---|---|---|---|
| `1D91h` | `10` | `04` | Default channel-probe timeout 16 → 4 (about 4 s → 1 s) |
| `1F56h` | `34` | `31` | On-screen text "about 4 secs" → "about 1 secs" |
| `28BDh` | `06` | `24` | Slave status `00h` means no drive: skip IDENTIFY and its 8 s wait |

A real slave never reports `00h` (a drive still spinning up reports `80h` or
`D0h`, which the original code already rejects), so no present drive is
skipped.

| File | Size | SHA-256 |
|---|---|---|
| `original/WBIDE.EXE` | 22713 | `ce3e43ccbda895b6d3bbf6262f0737ec8900e12c56a233342f1d0b70a229d5b8` |
| `patched/WBIDEFST.EXE` | 22713 | `a8e29d5c2a8ca3b853bb38d0b1d444cc09ef67d5bc2a1ce8ee445cd7a7f270da` |

## Usage

Use `patched/WBIDEFST.EXE` directly, or apply the patch to your own copy
with one of the methods below.

**DOS (DEBUG).** DEBUG will not write `.EXE` files, so work on a copy with
another extension. DEBUG loads it at 100h, so each address is the file offset
plus 100h. Each `e` command shows the old byte first; check it, then type the
new one and press Enter. If a byte does not match, quit with `q` without `w`.

```
COPY WBIDE.EXE WBIDEFST.BIN
DEBUG WBIDEFST.BIN
-e 1E91        (shows 10, type 04)
-e 2056        (shows 34, type 31)
-e 29BD        (shows 06, type 24)
-w
-q
REN WBIDEFST.BIN WBIDEFST.EXE
FC /B WBIDE.EXE WBIDEFST.EXE
```

**Python.** `python3 patch/patch_wbide.py WBIDE.EXE` writes `WBIDEFST.EXE`.
It checks every original byte first and writes nothing on a mismatch.

**IPS.** Apply `patch/wbide_fast.ips` with any IPS tool (Flips, Lunar IPS).

**Linux / macOS.**

```sh
cp WBIDE.EXE WBIDEFST.EXE
printf '\x04' | dd of=WBIDEFST.EXE bs=1 seek=$((0x1D91)) conv=notrunc
printf '\x31' | dd of=WBIDEFST.EXE bs=1 seek=$((0x1F56)) conv=notrunc
printf '\x24' | dd of=WBIDEFST.EXE bs=1 seek=$((0x28BD)) conv=notrunc
sha256sum WBIDEFST.EXE
```

## Command-line switches

These are undocumented; they were found in the disassembly.

Load as a device driver with `DEVICE=C:\path\WBIDEFST.EXE [switches]`, or as
a TSR with `WBIDEFST /D [switches]`. Without `/D` the program starts the
interactive disk configuration utility.

| Switch | Meaning |
|---|---|
| `/D` | Program mode only: install the driver resident. Must come first. |
| `/T:n` | Probe timeout per channel, about n × 0.25 s (n = 1..99). Default 16 in the original, 4 in the patched file. **Never use `/T:0`**: the counter wraps and the wait becomes about an hour. |
| `/S` | Single-sector transfers only (no multiple-sector mode). |
| `/L` | 16-bit data transfers instead of 32-bit. |
| `/C` | Install even when a Winbond IDE BIOS is detected; also skips the partition-sector check. |

The parser only accepts a few orders, so always use `/D /T:n /S /L /C` and
leave out what you do not need.

Notes:

- `/T:1` on the patched driver saves another ~0.75 s.
- If you add a real spinning hard disk, use a larger value such as `/T:8`.
- If "slow refresh" is enabled in the BIOS, all timeouts get 2 to 4 times longer.

## License

The patch files, script and documentation are MIT licensed (see `LICENSE`).
The executables are copyright Winbond Electronics Corp. and are included for
preservation only; see `THIRD_PARTY_NOTICE.md`.
