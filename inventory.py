#!/usr/bin/env python3
import os
import sys
import threading

MAX_CUSTOMERS=100

import sys

if len(sys.argv) != 4:
    print(f"Usage: {sys.argv[0]} <customers> <stock> <safe|unsafe>", file=sys.stderr)
    sys.exit(1)

customers, stock, mode = sys.argv[1], sys.argv[2], sys.argv[3]