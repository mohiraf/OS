# inventory.sh: Run Instructions

## Environment
- Linux (Ubuntu/Debian, or WSL on Windows) with GNU Bash 4 or newer
- Dependency: `flock` from util-linux (preinstalled on Ubuntu/Debian). Other commands used: `date`, `wc`, `tee`, `mkdir`, `cat`.
- Permissions: a normal user (no sudo). You need write access to the current folder, because the script creates `./shop_data/`.

## Run
```bash
chmod +x inventory.sh
./inventory.sh <customers> <stock> <safe|unsafe>

./inventory.sh 10 3 unsafe    # no lock: shows overselling
./inventory.sh 10 3 safe      # flock: correct result
```

## Output files (in ./shop_data/)
- `stock.txt`: the current stock
- `orders.txt`: one line per item sold
- `shop.log`: a timestamped log of every customer
- `stock.lock`: the lock file used by flock

## Exit codes
0 OK · 1 invalid input · 2 flock missing · 3 overselling / wrong stock · 4 customers timed out waiting for the lock
