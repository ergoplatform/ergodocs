"""Recalculate published amounts in integer nanoERG using EIP-15 and ergo v6.0.8."""

from decimal import Decimal
from pathlib import Path
import re
import unittest

DOCS = Path(__file__).resolve().parents[1] / "docs"
ERG = 1_000_000_000


def page(name):
    return (DOCS / name).read_text(encoding="utf-8")


def amounts(section):
    for row in section.splitlines():
        if row.startswith("| $"):
            yield tuple(Decimal(cell.strip().strip("$%")) for cell in row.strip("|").split("|"))


class SigmaUsdExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = page("uses/sigmausd/examples.md")
        cls.alice, cls.bob = text.split("## SigmaUSD (Stablecoin) Simplified")
        # Keep the same bank across all snapshots. SigUSD has two decimal places.
        cls.balance = 40 * ERG
        cls.outstanding = 20 * 100
        cls.reserve_supply = 1000

    def test_price_changes_and_redemption(self):
        self.assertIn("**40 ERG**", self.alice)
        self.assertIn("**20 SigUSD**", self.alice)
        self.assertIn("**5 SigUSD**", self.bob)
        prices = [Decimal(p) for p in ("4", "2", "1", "0.25")]
        start, payouts = list(amounts(self.alice)), list(amounts(self.bob))
        self.assertEqual([row[0] for row in start], prices)
        self.assertEqual([row[0] for row in payouts], prices)
        for (price, *state), (_, *paid) in zip(start, payouts):
            with self.subTest(price=price):
                rate = int(ERG / price) // 100
                needed = rate * self.outstanding
                liability = min(needed, self.balance)
                ratio = 100 * self.balance // needed
                self.assertEqual(state, [Decimal(needed) / ERG, ratio, Decimal(liability) / ERG,
                                         Decimal(self.balance - liability) / ERG])
                gross = min(rate, liability // self.outstanding) * 500
                fee = gross * 2 // 100
                net = gross - fee
                self.assertEqual([v * ERG for v in paid], [gross, fee, net, self.balance - net])

    def test_reserve_redemption_uses_output_ratio_after_fee(self):
        self.assertIn("100 of the 1,000 SigRSV", self.alice)
        for price, allowed in [(4, True), (2, False)]:
            with self.subTest(price=price):
                needed = (ERG // price // 100) * self.outstanding
                gross = (self.balance - needed) // self.reserve_supply * 100
                received = gross - gross * 2 // 100
                output = self.balance - received
                ratio = output * 100 // needed
                row = next(line for line in self.alice.splitlines() if line.startswith(f"- **At ${price}**"))
                for value in (gross, received, output):
                    self.assertIn(f"{Decimal(value) / ERG} ERG", row)
                self.assertIn(f"{ratio}%", row)
                self.assertEqual(ratio >= 400, allowed)
                self.assertIn("passes" if allowed else "rejects", row)

    def test_round_trip_and_operation_limits(self):
        bank = page("uses/sigmausd.md")
        for operation, condition in (
            ("Mint SigUSD", "At least 400%"), ("Redeem SigUSD", "No ratio floor"),
            ("Mint SigRSV", "At most 800% after block 460,000"), ("Redeem SigRSV", "At least 400%"),
        ):
            self.assertIn(f"| {operation} | {condition} |", bank)
        nominal = 5 * ERG
        fee = nominal * 2 // 100
        round_trip = page("uses/sigmausd/why-sigusd.md")
        for value in (nominal + fee, nominal - fee):
            for text in (bank, round_trip):
                self.assertIn(f"{Decimal(value) / ERG} ERG", text)
        self.assertIn(f"{Decimal(2 * fee) / ERG} ERG", round_trip)


class NodeExamples(unittest.TestCase):
    def test_box_minimum_and_balance(self):
        fees = page("dev/protocol/tx/min-fee.md")
        minimum = 200 * 360
        self.assertIn(f"{minimum:,} nanoERG ({Decimal(minimum) / ERG} ERG)", fees)
        values = [Decimal(n) for n in re.findall(r"(\d+(?:\.\d+)?) ERG",
                  fees.split("For a simple payment")[1].split("The three outputs")[0])]
        self.assertEqual(len(values), 4)
        self.assertEqual(values[2] * ERG, 1_000_000)
        self.assertEqual(values[0], sum(values[1:]))

    def test_rent_example(self):
        rent = page("mining/rent/rent-fees.md")
        period = 4 * 365 * 24 * 30
        fee = 105 * 1_250_000
        charge = Decimal(fee) / ERG
        reward = charge * 60_000_000 / period
        self.assertIn(f"{fee:,} nanoERG", rent)
        self.assertIn(f"{charge} ERG × 60,000,000 / {period:,} ≈ {reward:.2f} ERG per block", rent)
        self.assertIn(f"{1 - charge} ERG", rent)
        self.assertIn(f"{105 * 360:,} nanoERG", rent)
        self.assertIn(f"{900_000 + period:,}", page("mining/rent.md"))
