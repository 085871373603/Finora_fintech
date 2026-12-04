"""Clearly synthetic records used only in offline demonstration mode."""
from datetime import datetime


def initial_transactions():
    return [
        {"title": "Gaji bulanan", "category": "Pendapatan", "amount": 6500000, "kind": "income", "date": "Hari ini"},
        {"title": "Belanja kebutuhan", "category": "Pengeluaran", "amount": 425000, "kind": "expense", "date": "Kemarin"},
        {"title": "Pembayaran proyek", "category": "Pendapatan", "amount": 1250000, "kind": "income", "date": "2 hari lalu"},
        {"title": "Transportasi", "category": "Pengeluaran", "amount": 85000, "kind": "expense", "date": "3 hari lalu"},
    ]


def rupiah(amount: int | float) -> str:
    return "Rp " + f"{int(amount):,}".replace(",", ".")


def summarize(transactions):
    income = sum(int(item["amount"]) for item in transactions if item["kind"] == "income")
    expense = sum(int(item["amount"]) for item in transactions if item["kind"] == "expense")
    return {"income": income, "expense": expense, "balance": income - expense}
