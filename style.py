"""Shared chart styling so every figure in the project looks consistent."""

import matplotlib.pyplot as plt

COMPANY_NAMES = {
    "AAPL": "Apple",
    "MSFT": "Microsoft",
    "GOOGL": "Alphabet",
    "AMZN": "Amazon",
    "META": "Meta",
}

COLORS = {
    "AAPL": "#6b7280",
    "MSFT": "#2563eb",
    "GOOGL": "#16a34a",
    "AMZN": "#f59e0b",
    "META": "#7c3aed",
}

NAVY = "#1e3a5f"
ACCENT = "#c0392b"
SOURCE_NOTE = "Source: Yahoo Finance via yfinance"


def apply_style():
    plt.rcParams.update({
        "figure.dpi": 110,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
        "font.family": "DejaVu Sans",
        "font.size": 10.5,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 14,
        "axes.labelcolor": "#374151",
        "axes.edgecolor": "#d1d5db",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": "#e5e7eb",
        "grid.linewidth": 0.8,
        "xtick.color": "#4b5563",
        "ytick.color": "#4b5563",
        "legend.frameon": False,
    })


def add_footnote(fig, text=SOURCE_NOTE):
    fig.text(0.01, -0.02, text, fontsize=8.5, color="#6b7280", ha="left", va="top")
