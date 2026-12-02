"""Tek tercih tutarı (sitedeki pickStake ile aynı): 5.000–15.000 ₺, %60 modelin güveni, %40 oranın değeri."""


def pick_stake(p, o):
    if not p or not o:
        return 10000
    cl = lambda x: max(0.0, min(1.0, x))  # noqa: E731
    c, v = cl((p - 0.55) / 0.30), cl((p * o - 0.95) / 0.15)
    return round((5000 + 10000 * (0.6 * c + 0.4 * v)) / 500) * 500


def compare(rows):
    """rows: [(p, odds, hit)] -> sabit 10.000 ₺ ve yeni kuralla sonuç."""
    flat = sum(10000 * (o - 1) if h else -10000 for p, o, h in rows)
    new = sum(pick_stake(p, o) * (o - 1) if h else -pick_stake(p, o) for p, o, h in rows)
    staked = sum(pick_stake(p, o) for p, o, h in rows)
    return {"n": len(rows), "tuttu": sum(1 for r in rows if r[2]), "sabit 10 bin": round(flat), "yeni kural": round(new),
            "yatırılan": staked, "getiri %": round(100 * new / staked, 1) if staked else None}


def _rule(a, b, d, lo, span):
    """Aday kural: güven (p, lo..lo+span), değer (p×oran) ve düşük oran (1.20 → 1.70) ağırlıklarıyla 5–15 bin ₺."""
    cl = lambda x: max(0.0, min(1.0, x))  # noqa: E731

    def f(p, o):
        c, v, q = cl((p - lo) / span), cl((p * o - 0.95) / 0.15), cl((1.70 - o) / 0.50)
        tot = abs(a) + abs(b) + abs(d) or 1
        x = (a * c + b * v + d * q) / tot
        return 5000 + 10000 * cl(x if (a >= 0 and b >= 0 and d >= 0) else 0.5 + x / 2)
    return f


def tune(rows):
    """rows: [(gün, p, oran, tuttu)]. Kuralları ilk yarıda dener, en iyi 5'i ikinci yarıda sınar (günlüğe)."""
    rows = sorted(r for r in rows if r[1] and r[2])
    if len(rows) < 100:
        return None
    half = rows[len(rows) // 2][0]
    tr, te = [r for r in rows if r[0] < half], [r for r in rows if r[0] >= half]

    def pl(f, xs):
        return sum(f(p, o) * (o - 1) if h else -f(p, o) for _, p, o, h in xs)

    def roi(f, xs):  # yatırılan başına getiri (%): az tutar basan kural kendiliğinden "iyi" görünmesin
        st = sum(f(p, o) for _, p, o, _h in xs)
        return round(100 * pl(f, xs) / st, 2) if st else 0.0
    ws = (-1, -0.5, 0, 0.5, 1)
    cands = [(a, b, d, lo, sp) for a in ws for b in ws for d in ws for lo in (0.5, 0.6, 0.65, 0.7) for sp in (0.15, 0.25, 0.35)
             if (a, b, d) != (0, 0, 0)]
    scored = sorted(((roi(_rule(*k), tr), k) for k in cands), reverse=True)[:6]
    flat = lambda p, o: 10000  # noqa: E731
    return {"ayrım günü": half, "eğitim": len(tr), "sınama": len(te),
            "sabit %": [roi(flat, tr), roi(flat, te)], "şimdiki %": [roi(pick_stake, tr), roi(pick_stake, te)],
            "en iyiler": [{"kural": k, "eğitim %": s, "sınama %": roi(_rule(*k), te), "tümü %": roi(_rule(*k), rows)} for s, k in scored]}


def segments(rows, min_n=12):
    """rows: [(gün, bölüm, oran, tuttu)] -> bölüm başına ilk yarı / ikinci yarı tutan ve birim kâr; zayıftan güçlüye."""
    rows = sorted(rows)
    if not rows:
        return []
    half = rows[len(rows) // 2][0]
    by = {}
    for d, k, o, h in rows:
        x = by.setdefault(k, [[0, 0, 0.0], [0, 0, 0.0]])[0 if d < half else 1]
        x[0] += 1
        x[1] += 1 if h else 0
        x[2] += o - 1 if h else -1
    out = []
    for k, (a, b) in by.items():
        if a[0] + b[0] >= min_n:
            out.append((a[2] + b[2], f"{k}: {a[1]}/{a[0]} {a[2]:+.1f} | {b[1]}/{b[0]} {b[2]:+.1f} = {a[2] + b[2]:+.1f}"))
    return [t for _, t in sorted(out)]
