#!/usr/bin/env python3
"""Decode every QR PNG in a directory with zxing-cpp (what phones approximate).

    /usr/bin/python3 verify_qr.py <dir> <expected-url>

Exits 1 if any variant fails at native size or shrunk to 18% (phone at arm's
length) — that is the check for the whole generation step.

Do not swap in cv2.QRCodeDetector: it reports empty on rounded, gradient and
inverted modules that zxing reads fine, and OpenCV 5.x returns the decoded
string as the first element rather than an ok flag.

Setup once: /usr/bin/python3 -m pip install --user zxing-cpp opencv-python-headless
"""
import glob
import os
import sys

import cv2
import zxingcpp


def decode(img):
    res = zxingcpp.read_barcodes(img)
    return res[0].text if res else None


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    outdir, expected = sys.argv[1], sys.argv[2]
    files = sorted(p for p in glob.glob(os.path.join(outdir, "*.png"))
                   if not os.path.basename(p).startswith("_"))
    if not files:
        print("no QR PNGs in", outdir)
        sys.exit(1)

    bad = 0
    for path in files:
        img = cv2.imread(path)
        small = cv2.resize(img, None, fx=0.18, fy=0.18, interpolation=cv2.INTER_AREA)
        native, tiny = decode(img), decode(small)
        ok = native == expected and tiny == expected
        bad += not ok
        print(f"{os.path.basename(path):22} native={'OK' if native == expected else 'FAIL'}"
              f" 18%={'OK' if tiny == expected else 'FAIL'}  {native or '(undecoded)'}")
    print("PASS" if not bad else f"FAIL — {bad} variant(s) do not decode")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
