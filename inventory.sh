#!/bin/bash
# =============================================================
# inventory.sh - Concurrent inventory management demo
#
# Scenario: an online shop has a few units of a product left.
# Many customers (separate background processes) try to buy at
# the same time. Each purchase is a read-check-write sequence:
#     1. read stock   2. if stock > 0 take payment   3. write stock-1
# Without coordination two customers can both read "1" and both
# buy -> OVERSELLING and a wrong stock value.
#
# Modes:
#   unsafe : no locking (shows the race condition)
#   safe   : flock around the critical section (prevents it)
#
# Usage:  ./inventory.sh <customers> <stock> <safe|unsafe>
# Exit codes: 0 ok, 1 bad input, 2 missing tool, 3 integrity error,
#             4 some customers timed out waiting for the lock
# =============================================================

# ---------- settings ----------
DATA_DIR="./shop_data"
STOCK_FILE="$DATA_DIR/stock.txt"     # shared resource
ORDERS_FILE="$DATA_DIR/orders.txt"   # one line per successful sale
LOCK_FILE="$DATA_DIR/stock.lock"     # lock file used by flock
LOG_FILE="$DATA_DIR/shop.log"
LOCK_TIMEOUT=5                       # seconds a customer waits for the lock
MAX_CUSTOMERS=100

# ---------- functions ----------

# Print a message with a timestamp to screen and log file
log() {
    echo "$(date '+%H:%M:%S') $1" | tee -a "$LOG_FILE"
}

# Check the three arguments before doing anything
validate_input() {
    if [ $# -ne 3 ]; then
        echo "Usage: $0 <customers> <stock> <safe|unsafe>"
        exit 1
    fi
    if ! [[ $1 =~ ^[0-9]+$ ]] || [ "$1" -lt 1 ] || [ "$1" -gt $MAX_CUSTOMERS ]; then
        echo "Error: customers must be a number from 1 to $MAX_CUSTOMERS (got '$1')"
        exit 1
    fi
    if ! [[ $2 =~ ^[0-9]+$ ]]; then
        echo "Error: stock must be a whole number 0 or more (got '$2')"
        exit 1
    fi
    if [ "$3" != "safe" ] && [ "$3" != "unsafe" ]; then
        echo "Error: mode must be 'safe' or 'unsafe' (got '$3')"
        exit 1
    fi
    if ! command -v flock > /dev/null; then
        echo "Error: flock is not installed (package util-linux)"
        exit 2
    fi
}

# The critical section: check stock and sell one unit
buy_item() {
    local customer=$1
    local stock
    stock=$(cat "$STOCK_FILE")
    if [ "$stock" -gt 0 ]; then
        sleep 0.05                          # simulate payment processing
        echo $((stock - 1)) > "$STOCK_FILE"
        echo "customer $customer" >> "$ORDERS_FILE"
        log "Customer $customer bought 1 item (stock was $stock)"
    else
        log "Customer $customer: SOLD OUT"
    fi
}

# One customer process; uses a lock only in safe mode
customer() {
    local id=$1
    local mode=$2
    if [ "$mode" = "safe" ]; then
        (
            # wait at most LOCK_TIMEOUT seconds for the lock on file descriptor 9
            if ! flock -w $LOCK_TIMEOUT 9; then
                log "Customer $id gave up: lock busy for ${LOCK_TIMEOUT}s"
                exit 1
            fi
            buy_item "$id"
        ) 9> "$LOCK_FILE"
    else
        buy_item "$id"
    fi
}

# Show the final numbers and check they are consistent
report() {
    local start_stock=$1
    local sold final expected
    sold=$(wc -l < "$ORDERS_FILE")
    final=$(cat "$STOCK_FILE")
    expected=$((start_stock - sold))

    echo "----------------------------------------"
    echo "Mode:            $MODE"
    echo "Customers:       $CUSTOMERS"
    echo "Starting stock:  $start_stock"
    echo "Items sold:      $sold"
    echo "Final stock:     $final (should be $expected)"
    echo "----------------------------------------"

    if [ "$sold" -gt "$start_stock" ]; then
        log "PROBLEM: oversold by $((sold - start_stock)) item(s)"
        return 1
    elif [ "$final" -ne "$expected" ]; then
        log "PROBLEM: stock file is wrong"
        return 1
    else
        log "OK: no overselling, stock is correct"
        return 0
    fi
}

# Runs when the script ends (normally or Ctrl+C): stop any customer
# processes still running. The lock file is NOT deleted, because another
# copy of the script might be using it at this moment.
cleanup() {
    local running
    running=$(jobs -p)
    if [ -n "$running" ]; then
        kill $running 2> /dev/null
    fi
}

# ---------- main program ----------
validate_input "$@"
CUSTOMERS=$1
STOCK=$2
MODE=$3

trap cleanup EXIT
mkdir -p "$DATA_DIR"
echo "$STOCK" > "$STOCK_FILE"     # reset the shop
: > "$ORDERS_FILE"
log "=== New sale: $CUSTOMERS customers, $STOCK in stock, mode=$MODE ==="

# start every customer at the same time in the background
pids=()
for ((i = 1; i <= CUSTOMERS; i++)); do
    customer "$i" "$MODE" &
    pids+=($!)                   # remember each process ID
done

# wait for every customer process and count the ones that failed
timed_out=0
for pid in "${pids[@]}"; do
    if ! wait "$pid"; then
        timed_out=$((timed_out + 1))
    fi
done

if ! report "$STOCK"; then
    exit 3
elif [ "$timed_out" -gt 0 ]; then
    log "WARNING: $timed_out customer(s) were not served (lock timeout)"
    exit 4
fi
exit 0
