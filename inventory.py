#!/usr/bin/env python3
import os
import sys
import re
import threading

MAX_CUSTOMERS=100

def validate(c,s,m):
    if not re.fullmatch(r"[0-9]+", s) or 0>int(c)>MAX_CUSTOMERS: 
        print(f'Error: customers must be a number from 1 to {MAX_CUSTOMERS} (got \'{c}\')')
        return False 
    if not re.fullmatch(r"[0-9]+", s): 
        print(f'Error: stock must be a whole number 0 or more (got \'{s}\')')
        return False 
    if m.lower() not in ['safe','unsafe']:
        print(f'Error: mode must be "safe" or "unsafe" got ("{m}")')
        return False
    return True 

def buy_item():
    pass

if len(sys.argv) != 4:
    print(f"Usage: {sys.argv[0]} <customers> <stock> <safe|unsafe>", file=sys.stderr)
    sys.exit(1)

customers, stock, mode = sys.argv[1], sys.argv[2], sys.argv[3]
validate(customers,stock,mode)