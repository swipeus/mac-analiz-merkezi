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
