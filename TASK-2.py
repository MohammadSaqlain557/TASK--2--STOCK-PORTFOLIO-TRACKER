from __future__ import annotations
import csv
import sys
from pathlib import Path
from typing import Dict, Tuple, List


# Hardcoded prices (USD per share)
PRICES: Dict[str, float] = {
	"AAPL": 180.0,
	"TSLA": 250.0,
	"MSFT": 340.0,
	"GOOG": 140.0,
	"AMZN": 130.0,
}


def format_currency(value: float) -> str:
	return f"${value:,.2f}"


def parse_quantity(q: str) -> float:
	"""Parse quantity input into a float. Accepts integers or floats."""
	try:
		return float(q)
	except ValueError:
		raise


def input_holdings() -> List[Tuple[str, float]]:
	"""Interactively gather holdings from the user.

	Returns a list of (ticker, quantity).
	Type 'done' when finished.
	"""
	holdings: List[Tuple[str, float]] = []
	print("Enter your holdings. Type 'done' to finish. (Press Enter without typing to cancel)")
	while True:
		raw = input("Ticker (e.g. AAPL): ").strip()
		if raw == "" or raw.lower() == "done":
			break
		ticker = raw.upper()
		qty_raw = input("Quantity (shares): ").strip()
		if qty_raw == "":
			print("Empty quantity — skipping this ticker.")
			continue
		try:
			qty = parse_quantity(qty_raw)
			if qty <= 0:
				print("Quantity must be positive. Try again.")
				continue
		except ValueError:
			print("Invalid quantity. Use a number like 10 or 2.5")
			continue
		holdings.append((ticker, qty))
	return holdings


def calculate_portfolio(holdings: List[Tuple[str, float]], prices: Dict[str, float]) -> Tuple[List[Tuple[str, float, float]], float]:
	"""Calculate per-holding value and total.

	Returns a tuple (rows, total_value) where rows is a list of (ticker, qty, value).
	Unknown tickers use price 0 and are reported.
	"""
	rows: List[Tuple[str, float, float]] = []
	total = 0.0
	for ticker, qty in holdings:
		price = prices.get(ticker, 0.0)
		value = price * qty
		rows.append((ticker, qty, value))
		total += value
	return rows, total


def save_csv(path: Path, rows: List[Tuple[str, float, float]], total: float) -> None:
	with path.open("w", newline="", encoding="utf-8") as f:
		writer = csv.writer(f)
		writer.writerow(["Ticker", "Quantity", "Value (USD)"])
		for t, q, v in rows:
			writer.writerow([t, q, f"{v:.2f}"])
		writer.writerow([])
		writer.writerow(["Total", "", f"{total:.2f}"])


def save_txt(path: Path, rows: List[Tuple[str, float, float]], total: float) -> None:
	with path.open("w", encoding="utf-8") as f:
		f.write("Ticker\tQuantity\tValue (USD)\n")
		for t, q, v in rows:
			f.write(f"{t}\t{q}\t{v:.2f}\n")
		f.write("\n")
		f.write(f"Total:\t\t{total:.2f}\n")


def print_report(rows: List[Tuple[str, float, float]], total: float) -> None:
	print("\nPortfolio report")
	print("-" * 40)
	print(f"{'Ticker':8}{'Qty':>10}{'Value':>15}")
	for t, q, v in rows:
		price = PRICES.get(t, 0.0)
		price_str = format_currency(price) if price else "(unknown)"
		print(f"{t:8}{q:10g}{format_currency(v):>15}  @ {price_str}")
	print("-" * 40)
	print(f"TOTAL:{format_currency(total):>31}")


def demo_run() -> int:
	demo_holdings = [("AAPL", 10), ("TSLA", 2.5), ("XYZ", 5)]
	rows, total = calculate_portfolio(demo_holdings, PRICES)
	print_report(rows, total)
	out = Path.cwd() / "portfolio_demo.csv"
	save_csv(out, rows, total)
	print(f"\nSaved demo CSV to: {out}")
	return 0


def main(argv: List[str] | None = None) -> int:
	argv = argv if argv is not None else sys.argv[1:]
	if "--demo" in argv:
		return demo_run()

	holdings = input_holdings()
	if not holdings:
		print("No holdings entered. Exiting.")
		return 0

	rows, total = calculate_portfolio(holdings, PRICES)
	print_report(rows, total)

	save = input("Save result? (y/n): ").strip().lower()
	if save == "y":
		fmt = input("Format (csv/txt) [csv]: ").strip().lower() or "csv"
		filename = input("Filename (leave empty for portfolio_out): ").strip() or "portfolio_out"
		path = Path(filename)
		if fmt == "csv":
			if path.suffix.lower() != ".csv":
				path = path.with_suffix(".csv")
			save_csv(path, rows, total)
		else:
			if path.suffix.lower() != ".txt":
				path = path.with_suffix(".txt")
			save_txt(path, rows, total)
		print(f"Saved to {path.resolve()}")

	return 0


if __name__ == "__main__":
	raise SystemExit(main())