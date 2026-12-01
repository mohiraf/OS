# Simple Inventory Demo: Run Instructions (`inventory.sh` & `inventory.py`)

## Environment
- **Bash (`inventory.sh`)**: Linux (Ubuntu/Debian, or WSL on Windows) with GNU Bash 4+, `flock` (`util-linux`), and standard coreutils (`date`, `wc`, `tee`, `mkdir`, `cat`).
- **Python (`inventory.py`)**: Cross-platform (Windows, macOS, Linux) with **Python 3.6+** (uses standard library only: `threading`, `sys`, `os`, `re`).
- **Permissions**: Normal user (no `sudo`). Requires write access to the current folder if generating `./shop_data/`.

## Run

### Bash
```bash
chmod +x inventory.sh
./inventory.sh <customers> <stock> <safe|unsafe>

./inventory.sh 10 3 unsafe    # no lock: shows overselling
./inventory.sh 10 3 safe      # flock: correct result
```

### Python
```bash
python3 inventory.py <customers> <stock> <safe|unsafe>

python3 inventory.py 10 3 unsafe    # no lock: shows overselling
python3 inventory.py 10 3 safe      # threading.Lock: correct result
```

## Output files (in `./shop_data/`)
- `stock.txt`: the current stock  
- `orders.txt`: one line per item sold (Bash only; Python uses a local variable)
- `shop.log`: a timestamped log of every customer 
- `stock.lock`: the lock file used by `flock` (Bash only; Python uses an in-memory `threading.Lock`)

## Exit codes
`0` OK · `1` invalid input · `2` flock missing (Bash only) · `3` overselling / wrong stock · `4` customers timed out waiting for the lock
