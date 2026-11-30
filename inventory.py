#!/usr/bin/env python3
import os, sys, re, threading, time

MAX_CUSTOMERS=100
lock=threading.Lock()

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

def buy_item(i):
    global stock
    if stock>0:
        time.sleep(0.05)
        print(f'#{i} Customer bought 1 item (stock was {stock})')
        stock-=1
    else: print('SOLD OUT')

def customer(c,mode):
    if mode.lower()=='safe': 
        with lock:
            buy_item(c)
    else:buy_item(c)



if len(sys.argv) != 4:
    print(f"Usage: {sys.argv[0]} <customers> <stock> <safe|unsafe>", file=sys.stderr)
    sys.exit(1)

customers, stock, mode = sys.argv[1], sys.argv[2], sys.argv[3]

if validate(customers,stock,mode):
    stock=int(stock)
    for i in range(1,int(customers)+1):
        threading.Thread(target=customer, args=(i,mode,)).start()        