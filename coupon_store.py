import threading
from datetime import datetime
from copy import deepcopy

_lock = threading.Lock()

class CouponStore:
    def __init__(self):
        # coupons keyed by code
        self.coupons = {}
        # track usage per user: {userId: {code: count}}
        self.usage = {}
        # users in system (seed)
        self.users = {}
    def load_seed(self, seed):
        # seed coupons and a demo user
        for c in seed.get("coupons", []):
            self.coupons[c["code"]] = c
        for u in seed.get("users", []):
            self.users[u["email"]] = u
    def get_user_by_email(self, email):
        return self.users.get(email)
    def create_coupon(self, c):
        code = c.get("code")
        if not code:
            raise ValueError("coupon code required")
        if code in self.coupons:
            # reject duplicates as assignment suggests we document choice
            raise ValueError("coupon code already exists")
        self.coupons[code] = deepcopy(c)
    def _is_within_dates(self, c):
        now = datetime.utcnow()
        fmt = "%Y-%m-%d"
        sd = c.get("startDate")
        ed = c.get("endDate")
        try:
            if sd and datetime.strptime(sd, fmt) > now:
                return False
            if ed and datetime.strptime(ed, fmt) < now:
                return False
        except Exception:
            # malformed dates treat as invalid
            return False
        return True
    def _check_usage_limit(self, code, user):
        ulimit = self.coupons[code].get("usageLimitPerUser")
        if ulimit is None:
            return True
        user_usage = self.usage.get(user.get("userId"), {}).get(code, 0)
        return user_usage < ulimit
    def _cart_value(self, cart):
        total = 0
        items = cart.get("items", [])
        for it in items:
            total += it.get("unitPrice",0) * it.get("quantity",1)
        return total
    def _matches_eligibility(self, c, user, cart):
        elig = c.get("eligibility", {})
        # user-based
        if elig.get("allowedUserTiers"):
            if user.get("userTier") not in elig.get("allowedUserTiers"):
                return False
        if elig.get("minLifetimeSpend") is not None:
            if user.get("lifetimeSpend",0) < elig.get("minLifetimeSpend"):
                return False
        if elig.get("minOrdersPlaced") is not None:
            if user.get("ordersPlaced",0) < elig.get("minOrdersPlaced"):
                return False
        if elig.get("firstOrderOnly"):
            if user.get("ordersPlaced",0) != 0 and user.get("ordersPlaced",0) is not None:
                return False
        if elig.get("allowedCountries"):
            if user.get("country") not in elig.get("allowedCountries"):
                return False
        # cart-based
        cart_value = self._cart_value(cart)
        if elig.get("minCartValue") is not None:
            if cart_value < elig.get("minCartValue"):
                return False
        items = cart.get("items", [])
        categories = [it.get("category") for it in items]
        if elig.get("applicableCategories"):
            # valid if at least one item in cart is from these categories
            if not any(cat in elig.get("applicableCategories") for cat in categories):
                return False
        if elig.get("excludedCategories"):
            # invalid if any excluded category appears
            if any(cat in elig.get("excludedCategories") for cat in categories):
                return False
        if elig.get("minItemsCount") is not None:
            total_qty = sum(it.get("quantity",1) for it in items)
            if total_qty < elig.get("minItemsCount"):
                return False
        return True
    def _compute_discount(self, c, cart_value):
        t = c.get("discountType")
        v = c.get("discountValue",0)
        if t == "FLAT":
            return min(v, cart_value)
        elif t == "PERCENT":
            raw = (v/100.0) * cart_value
            maxd = c.get("maxDiscountAmount")
            if maxd is not None:
                return min(raw, maxd)
            return raw
        else:
            return 0
    def find_best_coupon(self, user, cart):
        eligible = []
        now = datetime.utcnow()
        for code, c in self.coupons.items():
            if not self._is_within_dates(c):
                continue
            if not self._check_usage_limit(code, user):
                continue
            if not self._matches_eligibility(c, user, cart):
                continue
            cart_value = self._cart_value(cart)
            discount = self._compute_discount(c, cart_value)
            if discount <= 0:
                continue
            eligible.append({"coupon": c, "discount": discount})
        if not eligible:
            return None
        # determine best: highest discount, then earliest endDate, then lexicographically smaller code
        def sort_key(x):
            endDate = x["coupon"].get("endDate") or "9999-12-31"
            return (-x["discount"], endDate, x["coupon"].get("code",""))
        eligible.sort(key=sort_key)
        return eligible[0]
    # optional: when a coupon is applied, increase usage
    def redeem_coupon(self, code, userId):
        with _lock:
            self.usage.setdefault(userId, {})
            self.usage[userId][code] = self.usage[userId].get(code,0) + 1

# seed data includes demo coupons and the required demo login user
seed_data = {
    "users": [
        {
            "email": "hire-me@anshumat.org",
            "password": "HireMe@2025!",
            "userId": "demo-hireme",
            "userTier": "NEW",
            "country": "IN",
            "lifetimeSpend": 0,
            "ordersPlaced": 0
        }
    ],
    "coupons": [
        {
            "code": "WELCOME100",
            "description": "Flat 100 off for new users",
            "discountType": "FLAT",
            "discountValue": 100,
            "startDate": "2020-01-01",
            "endDate": "2099-12-31",
            "usageLimitPerUser": 1,
            "eligibility": {"firstOrderOnly": True, "allowedUserTiers": ["NEW"]}
        },
        {
            "code": "FESTIVE10",
            "description": "10% off up to 200 for electronics",
            "discountType": "PERCENT",
            "discountValue": 10,
            "maxDiscountAmount": 200,
            "startDate": "2020-01-01",
            "endDate": "2099-12-31",
            "usageLimitPerUser": 2,
            "eligibility": {"applicableCategories": ["electronics"], "minCartValue": 500}
        },
        {
            "code": "BIGSAVE20",
            "description": "20% off up to 500",
            "discountType": "PERCENT",
            "discountValue": 20,
            "maxDiscountAmount": 500,
            "startDate": "2020-01-01",
            "endDate": "2099-12-31",
            "eligibility": {"minCartValue": 2000}
        }
    ]
}
