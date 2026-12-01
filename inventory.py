#!/usr/bin/env python3
import os, sys, re, threading, time
from datetime import datetime

DATA_DIR = './shop_data'
LOG_FILE = os.path.join(DATA_DIR, 'shop.log')
STOCK_FILE = os.path.join(DATA_DIR, 'stock.txt')
LOCK_TIMEOUT=5 
MAX_CUSTOMERS=100

lock=io_lock=threading.Lock()
timed_out=sold=0

def log(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    line = f"{timestamp} {msg}"
    with io_lock:
        print(line)
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')

def validate(args):
    if len(args) != 4:
        print(f"Usage: {args[0]} <customers> <stock> <safe|unsafe>")
        sys.exit(1)

    c, s, m = args[1], args[2], args[3]

    if not re.fullmatch(r'[0-9]+', c) or 0>int(c)>MAX_CUSTOMERS: 
        print(f'Error: customers must be a number from 1 to {MAX_CUSTOMERS} (got \'{c}\')')
        sys.exit(1)
    if not re.fullmatch(r'[0-9]+', s): 
        print(f'Error: stock must be a whole number 0 or more (got \'{s}\')')
        sys.exit(1) 
    if m not in ('safe','unsafe'):
        print(f'Error: mode must be "safe" or "unsafe" got ("{m}")')
        sys.exit(1)

    return int(c), int(s), m

def buy_item(i):
    global sold
    with open(STOCK_FILE, 'r', encoding='utf-8') as f:
        line = f.read().strip()
        stock = int(line) if line else 0
    
    
    if stock>0:
        time.sleep(0.05)
        print(f'#{i} Customer bought 1 item (stock was {stock})')
        with open(STOCK_FILE, 'w', encoding='utf-8') as f: f.write(f'{stock - 1}\n')
        sold+=1
    else: print(f'#{i} SOLD OUT')

def customer(customer_id, mode):
    global timed_out
    if mode == 'safe':
        acquired = lock.acquire(timeout=LOCK_TIMEOUT)
        if not acquired:
            log(f'Customer {customer_id} gave up: lock busy for {LOCK_TIMEOUT}s')
            with io_lock:
                timed_out += 1
            return
        try:
            buy_item(customer_id)
        finally:
            lock.release()
    else:
        buy_item(customer_id)

def report(customers, start_stock, mode):
    global sold 
    expected = start_stock - sold

    with open(STOCK_FILE, 'r', encoding='utf-8') as f: final=int(f.read().strip())

    print('----------------------------------------')
    print(f'Mode:            {mode}')
    print(f'Customers:       {customers}')
    print(f'Starting stock:  {start_stock}')
    print(f'Items sold:      {sold}')
    print(f'Final stock:     {final} (should be {expected})')
    print('----------------------------------------')

    if sold > start_stock:
        log(f'PROBLEM: oversold by {sold - start_stock} item(s)')
        return False
    elif final != expected:
        log('PROBLEM: stock file is wrong')
        return False
    else:
        log('OK: no overselling, stock is correct')
        return True

def main():
    customers, stock, mode = validate(sys.argv)

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(STOCK_FILE, 'w', encoding='utf-8') as f:
        f.write(f'{stock}\n')

    log(f'=== New sale: {customers} customers, {stock} in stock, mode={mode} ===')

    threads = []

    for i in range(1, customers+1):
        t = threading.Thread(target=customer, args=(i,mode))
        t.start()
        threads.append(t)

    for t in threads: 
        t.join()

    if not report(customers, stock, mode):
        sys.exit(3) 
    elif timed_out>0:
        log(f'WARNING: {timed_out} customer(s) were not served (lock timeout)')
        sys.exit(4)

    sys.exit(0)

if __name__ == '__main__':
    main()





