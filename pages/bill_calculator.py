"""Bill calculation helper (pure Python, no browser interaction)."""
from decimal import Decimal, ROUND_HALF_UP


class BillCalculator:
    """Computes subtotal, tax and total from a list of cart items."""

    def __init__(self, items, tax_rate):
        self.items = items          # [{'name', 'price', 'qty'}]
        self.tax_rate = Decimal(str(tax_rate))

    @staticmethod
    def _money(value):
        return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def subtotal(self):
        total = Decimal("0")
        for item in self.items:
            total += Decimal(str(item["price"])) * item.get("qty", 1)
        return float(self._money(total))

    def tax(self):
        return float(self._money(Decimal(str(self.subtotal())) * self.tax_rate))

    def total(self):
        return float(self._money(Decimal(str(self.subtotal())) + Decimal(str(self.tax()))))

    @staticmethod
    def amounts_match(a, b, tolerance=0.001):
        return abs(a - b) < tolerance

    def print_bill(self, website_subtotal=None, website_tax=None, website_total=None):
        line = "-" * 52
        print("\n" + line)
        print(f"{'ITEMIZED BILL':^52}")
        print(line)
        print(f"{'#':<3}{'Product':<32}{'Qty':>5}{'Price':>12}")
        print(line)
        for i, item in enumerate(self.items, start=1):
            print(f"{i:<3}{item['name']:<32}{item.get('qty', 1):>5}{'$' + format(item['price'], '.2f'):>12}")
        print(line)
        rows = [
            ("Subtotal", self.subtotal(), website_subtotal),
            (f"Tax ({self.tax_rate * 100:.0f}%)", self.tax(), website_tax),
            ("Total", self.total(), website_total),
        ]
        print(f"{'':<20}{'Calculated':>14}{'Website':>12}{'':>6}")
        for label, calc, site in rows:
            site_str = f"${site:.2f}" if site is not None else "-"
            mark = ""
            if site is not None:
                mark = "OK" if self.amounts_match(calc, site) else "DIFF"
            print(f"{label:<20}{'$' + format(calc, '.2f'):>14}{site_str:>12}{mark:>6}")
        print(line + "\n")
