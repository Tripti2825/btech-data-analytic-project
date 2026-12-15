"""Chart and Star Schema diagram generator for Customer Segmentation using RFM."""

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
    """Draw a clean Star Schema diagram for the RFM retail warehouse."""
    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.5)
    ax.axis("off")
    ax.set_title("Star Schema Diagram — Customer Segmentation (RFM)", fontsize=15, fontweight="bold", pad=12)

    def box(x, y, w, h, title, lines, header_color="#1f4e78"):
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08", linewidth=1.5, edgecolor=header_color, facecolor="#f8fafc")
        ax.add_patch(rect)
        hdr = patches.FancyBboxPatch((x, y + h - 0.55), w, 0.55, boxstyle="round,pad=0.08", linewidth=0, facecolor=header_color)
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - 0.28, title, color="white", fontsize=11, fontweight="bold", ha="center", va="center")
        for idx, line in enumerate(lines):
            ax.text(x + 0.16, y + h - 0.85 - idx * 0.34, line, color="#1e293b", fontsize=9.2, ha="left", va="center")

    box(3.8, 1.5, 3.4, 3.6, "FACT_TRANSACTIONS", [
        "PK  TransactionKey",
        "    InvoiceNo",
        "FK  CustomerID -> Dim_Customer",
        "FK  ProductID -> Dim_Product",
        "FK  DateKey -> Dim_Date",
        "    Quantity, UnitPrice",
        "    NetAmount, OrderStatus",
    ], "#0f766e")

    box(0.3, 3.6, 2.8, 2.3, "DIM_CUSTOMER", [
        "PK  CustomerID",
        "    Country",
        "    FirstOrderDate",
        "    LastOrderDate",
    ], "#1d4ed8")

    box(0.3, 0.5, 2.8, 2.3, "DIM_PRODUCT", [
        "PK  ProductID",
        "    ProductName",
        "    Category",
        "    UnitPrice",
    ], "#1d4ed8")

    box(7.9, 2.1, 2.8, 2.5, "DIM_DATE", [
        "PK  DateKey",
        "    FullDate",
        "    Year, Quarter",
        "    Month, MonthName",
    ], "#1d4ed8")

    arrow_kw = dict(arrowstyle="-|>", lw=1.8, color="#475569")
    ax.annotate("", xy=(3.15, 4.6), xytext=(3.8, 3.8), arrowprops=arrow_kw)
    ax.annotate("", xy=(3.15, 1.8), xytext=(3.8, 2.5), arrowprops=arrow_kw)
    ax.annotate("", xy=(7.85, 3.3), xytext=(7.2, 3.3), arrowprops=arrow_kw)

    fig.tight_layout()
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def main() -> None:
    """Generate Star Schema and RFM visual charts into outputs/charts/."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    seg_df = pd.read_csv(TABLES_DIR / "rfm_segment_summary.csv")
    rfm_df = pd.read_csv(TABLES_DIR / "rfm_customer_segments.csv")

    draw_star_schema(CHARTS_DIR / "er_star_schema.png")

    # Chart 1: Segment Customers vs Revenue Share
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    palette = sns.color_palette("viridis", len(seg_df))
    sns.barplot(data=seg_df, x="CustomerCount", y="Segment", hue="Segment", palette=palette, legend=False, ax=axes[0])
    axes[0].set_title("Customer Count by RFM Segment", fontweight="bold")
    axes[0].set_xlabel("Number of Customers")
    axes[0].set_ylabel("")
    for p in axes[0].patches:
        w = p.get_width()
        axes[0].text(w + 2, p.get_y() + p.get_height() / 2, f"{int(w)}", va="center", fontsize=9)

    sns.barplot(data=seg_df, x="TotalRevenue", y="Segment", hue="Segment", palette=palette, legend=False, ax=axes[1])
    axes[1].set_title("Net Revenue ($) by RFM Segment", fontweight="bold")
    axes[1].set_xlabel("Net Revenue (USD)")
    axes[1].set_ylabel("")
    for p in axes[1].patches:
        w = p.get_width()
        axes[1].text(w + 500, p.get_y() + p.get_height() / 2, f"${w:,.0f}", va="center", fontsize=9)

    fig.suptitle("RFM Segment Size & Revenue Contribution", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "rfm_segment_overview.png", dpi=180)
    plt.close(fig)

    # Chart 2: Recency vs Monetary scatter colored by Segment
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    sns.scatterplot(
        data=rfm_df, x="RecencyDays", y="Monetary", hue="Segment", size="Frequency",
        sizes=(25, 220), alpha=0.78, palette="Set2", ax=ax
    )
    ax.set_title("Recency vs. Monetary Value by RFM Segment (Bubble Size = Frequency)", fontweight="bold")
    ax.set_xlabel("Recency (Days Since Last Purchase)")
    ax.set_ylabel("Net Monetary Spend (USD)")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", title="Segment / Freq")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "rfm_recency_monetary_scatter.png", dpi=180)
    plt.close(fig)

    # Chart 3: Country-wise Revenue Share
    country_df = rfm_df.groupby("Country", as_index=False)["Monetary"].sum().sort_values("Monetary", ascending=False)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    sns.barplot(data=country_df, x="Country", y="Monetary", hue="Country", palette="Blues_d", legend=False, ax=ax)
    ax.set_title("Net Customer Revenue by Country", fontweight="bold")
    ax.set_xlabel("Country")
    ax.set_ylabel("Net Revenue (USD)")
    for p in ax.patches:
        h = p.get_height()
        ax.text(p.get_x() + p.get_width() / 2, h + 400, f"${h:,.0f}", ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "rfm_country_revenue.png", dpi=180)
    plt.close(fig)

    print(f"[CHARTS] Saved Star Schema + 3 RFM charts to {CHARTS_DIR}")


if __name__ == "__main__":
    main()
