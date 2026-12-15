"""Chart and Star Schema diagram generator for Product Returns & Refund Analysis."""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TABLES_DIR = PROJECT_ROOT / "outputs" / "tables"
CHARTS_DIR = PROJECT_ROOT / "outputs" / "charts"

sns.set_theme(style="whitegrid")


def draw_star_schema(out_path: Path) -> None:
    """Draw Star Schema diagram showing Fact_Orders, Fact_Returns, and Fact_Orphan_Returns."""
    fig, ax = plt.subplots(figsize=(11, 6.8))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.8)
    ax.axis("off")
    ax.set_title("Star Schema Diagram — Product Returns & Refund Analysis", fontsize=14.5, fontweight="bold", pad=12)

    def box(x, y, w, h, title, lines, header_color="#1f4e78"):
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08", linewidth=1.5, edgecolor=header_color, facecolor="#f8fafc")
        ax.add_patch(rect)
        hdr = patches.FancyBboxPatch((x, y + h - 0.52), w, 0.52, boxstyle="round,pad=0.08", linewidth=0, facecolor=header_color)
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - 0.26, title, color="white", fontsize=10.5, fontweight="bold", ha="center", va="center")
        for idx, line in enumerate(lines):
            ax.text(x + 0.14, y + h - 0.80 - idx * 0.32, line, color="#1e293b", fontsize=9.0, ha="left", va="center")

    box(3.8, 3.8, 3.4, 2.5, "FACT_ORDERS", [
        "PK  OrderLineID",
        "    OrderID, CustomerID",
        "FK  ProductID, DateKey",
        "    SoldQty, GrossRevenue",
    ], "#0f766e")

    box(3.8, 0.5, 3.4, 2.6, "FACT_RETURNS", [
        "PK  ReturnID",
        "FK  OrderID, ProductID",
        "FK  DateKey",
        "    ReturnQty, RefundAmount",
        "    ReturnReason, ReturnType",
    ], "#b45309")

    box(0.3, 2.2, 2.8, 2.3, "DIM_PRODUCT", [
        "PK  ProductID",
        "    ProductName",
        "    Category",
        "    UnitPrice",
    ], "#1d4ed8")

    box(7.9, 3.9, 2.8, 2.3, "DIM_DATE", [
        "PK  DateKey",
        "    FullDate, Year",
        "    Quarter, MonthName",
    ], "#1d4ed8")

    box(7.9, 0.6, 2.8, 2.3, "FACT_ORPHAN_RETURNS", [
        "PK  ReturnID",
        "    Unmatched OrderID",
        "    RefundAmount",
        "    OrphanReason",
    ], "#b91c1c")

    arrow_kw = dict(arrowstyle="-|>", lw=1.7, color="#475569")
    ax.annotate("", xy=(3.15, 3.7), xytext=(3.8, 4.7), arrowprops=arrow_kw)
    ax.annotate("", xy=(3.15, 2.9), xytext=(3.8, 1.8), arrowprops=arrow_kw)
    ax.annotate("", xy=(7.85, 5.0), xytext=(7.2, 5.0), arrowprops=arrow_kw)
    ax.annotate("", xy=(7.85, 4.6), xytext=(7.2, 2.1), arrowprops=arrow_kw)

    fig.tight_layout()
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def main() -> None:
    """Generate Star Schema and Product Returns charts into outputs/charts/."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    cat_df = pd.read_csv(TABLES_DIR / "returns_by_category.csv")
    prod_df = pd.read_csv(TABLES_DIR / "returns_by_product.csv")
    top5 = pd.read_csv(TABLES_DIR / "top5_return_reasons.csv")

    draw_star_schema(CHARTS_DIR / "er_star_schema.png")

    # Chart 1: Category Return Rate & Refund Leakage
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    sns.barplot(data=cat_df, x="Category", y="UnitReturnRatePct", hue="Category", palette="Reds_r", legend=False, ax=axes[0])
    axes[0].set_title("Unit Return Rate (%) by Category", fontweight="bold")
    axes[0].set_ylabel("Unit Return Rate (%)")
    for p in axes[0].patches:
        h = p.get_height()
        axes[0].text(p.get_x() + p.get_width() / 2, h + 0.4, f"{h:.1f}%", ha="center", fontsize=9)

    sns.barplot(data=cat_df, x="Category", y="RefundAmount", hue="Category", palette="Oranges_r", legend=False, ax=axes[1])
    axes[1].set_title("Total Refund Amount ($) by Category", fontweight="bold")
    axes[1].set_ylabel("Refund Amount (USD)")
    for p in axes[1].patches:
        h = p.get_height()
        axes[1].text(p.get_x() + p.get_width() / 2, h + 200, f"${h:,.0f}", ha="center", fontsize=9)

    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "returns_category_kpis.png", dpi=180)
    plt.close(fig)

    # Chart 2: Top 5 Return Reasons
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    sns.barplot(data=top5, x="ReturnedUnits", y="ReturnReason", hue="ReturnReason", palette="rocket", legend=False, ax=ax)
    ax.set_title("Top 5 Return Reasons (Returned Units & Refund Impact)", fontweight="bold")
    ax.set_xlabel("Returned Units")
    ax.set_ylabel("")
    for p, (_, row) in zip(ax.patches, top5.iterrows()):
        w = p.get_width()
        ax.text(w + 3, p.get_y() + p.get_height() / 2, f"{int(w)} units (${row['RefundAmount']:,.0f})", va="center", fontsize=9)
    ax.set_xlim(0, top5["ReturnedUnits"].max() * 1.32)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "returns_top5_reasons.png", dpi=180)
    plt.close(fig)

    # Chart 3: Top 10 Products by Return Rate
    top10_prod = prod_df.head(10)
    fig, ax = plt.subplots(figsize=(10, 5.2))
    sns.barplot(data=top10_prod, x="UnitReturnRatePct", y="ProductName", hue="Category", dodge=False, palette="Set2", ax=ax)
    ax.set_title("Top 10 Products by Unit Return Rate (%)", fontweight="bold")
    ax.set_xlabel("Unit Return Rate (%)")
    ax.set_ylabel("")
    for p in ax.patches:
        w = p.get_width()
        if w > 0:
            ax.text(w + 0.4, p.get_y() + p.get_height() / 2, f"{w:.1f}%", va="center", fontsize=8.5)
    ax.set_xlim(0, top10_prod["UnitReturnRatePct"].max() * 1.20)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "returns_top10_products.png", dpi=180)
    plt.close(fig)

    print(f"[CHARTS] Saved Star Schema + 3 Returns charts to {CHARTS_DIR}")


if __name__ == "__main__":
    main()
