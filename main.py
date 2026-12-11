import sys, json
ASSETS = ("ETH", "SOL", "RAY")
hist = {a: [] for a in ASSETS}
pos = None
entry = peak = 0.0
age = step = 0
traded = False
def emit(obj):
    sys.stdout.write(json.dumps(obj, separators=(",", ":")) + "\n")
    sys.stdout.flush()
def momentum(a):
    h = hist[a]
    if len(h) < 9 or h[-9] <= 0:
        return None
    return h[-1] / h[-9] - 1.0
def strongest():
    best, best_r = None, None
    for a in ASSETS:
        r = momentum(a)
        if r is not None and (best_r is None or r > best_r):
            best, best_r = a, r
    return best, best_r
for raw in sys.stdin:
    raw = raw.strip()
    if not raw:
        continue
    try:
        msg = json.loads(raw)
        asset = str(msg.get("asset", msg.get("symbol", ""))).upper()
        close = float(msg.get("close", msg.get("price", 0)))
    except Exception:
        emit({"action": "hold"})
        continue
    step += 1
    if asset in hist and close > 0:
        hist[asset].append(close)
        del hist[asset][:-64]
    if pos is not None:
        if asset == pos and close > 0:
            age += 1
            peak = max(peak, close)
            if close < peak * 0.99 or close < entry * 0.99 or age >= 32:
                emit({"action": "sell", "asset": pos, "pct": 100})
                pos, age = None, 0
                continue
        emit({"action": "hold"})
        continue
    best, best_r = strongest()
    rising = best is not None and len(hist[best]) >= 2 and hist[best][-1] > hist[best][-2]
    signal = best_r is not None and best_r > 0.015 and rising
    forced = step >= 200 and not traded and best is not None
    if signal or forced:
        pos, entry, peak, age, traded = best, hist[best][-1], hist[best][-1], 0, True
        emit({"action": "buy", "asset": best, "pct": 20})
    else:
        emit({"action": "hold"})
