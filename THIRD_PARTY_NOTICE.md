# Third-party notice

## WBIDE.EXE

- **Product:** W83C759A-B IDE Accelerator DOS Device Driver, version 2.06-01
- **Dates:** first edition Aug-10-1993, this edition Apr-23-1996
- **Copyright:** (C) 1993-1996 Winbond Electronics Corp. All rights reserved.

| File | Contents |
|---|---|
| `original/WBIDE.EXE` | Unmodified original driver |
| `patched/WBIDEFST.EXE` | The same driver with 3 bytes changed (see `patch/wbide_fast.diff`) |

Both executables are included **for preservation and convenience only**. This
driver shipped on the driver diskette that came with Winbond W83759(A)F based
VESA Local Bus IDE/multi-I/O cards in the mid-1990s. It has not been sold or
supported for decades and is hard to find today.

The executables remain the property of their copyright holder. They are **not**
covered by the MIT license of this repository, and no rights to them are
granted or implied. The project is not affiliated with or endorsed by Winbond
Electronics Corp.

If you are the copyright holder and want these files removed, please open an
issue and they will be taken down. The patch files in `patch/` do not contain
the driver and can still be applied to a copy obtained elsewhere.
