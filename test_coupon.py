import json
from coupon_store import CouponStore, seed_data

def test_best_coupon_simple():
    store = CouponStore()
    store.load_seed(seed_data)
    user = {"userId":"u1", "userTier":"NEW", "country":"IN", "lifetimeSpend":0, "ordersPlaced":0}
    cart = {"items":[{"productId":"p1","category":"electronics","unitPrice":1500,"quantity":1}]}
    res = store.find_best_coupon(user, cart)
    assert res is not None
    # WELCOME100 gives 100 flat, FESTIVE10 gives 150 (10% of 1500) capped by 200 -> 150, so FESTIVE10 is better
    assert res["coupon"]["code"] in ("FESTIVE10","BIGSAVE20")
    assert res["discount"] > 0

def test_coupon_usage_limit():
    store = CouponStore()
    store.load_seed(seed_data)
    user = {"userId":"demo-hireme", "userTier":"NEW", "country":"IN", "lifetimeSpend":0, "ordersPlaced":0}
    cart = {"items":[{"productId":"p1","category":"fashion","unitPrice":100,"quantity":2}]}
    # WELCOME100 should be valid first time
    r1 = store.find_best_coupon(user, cart)
    assert r1 is not None and r1["coupon"]["code"] == "WELCOME100"
    store.redeem_coupon("WELCOME100", user["userId"])
    # second time should not be allowed (usageLimitPerUser =1)
    r2 = store.find_best_coupon(user, cart)
    assert r2 is None or r2["coupon"]["code"] != "WELCOME100"
