"""Chart, Pair Matrix heatmap, and Star Schema generator for Market Basket Analysis."""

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
    """Draw Star Schema diagram for Market Basket Analysis."""
    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6.5)
    ax.axis("off")
    ax.set_title("Star Schema Diagram — Market Basket Analysis", fontsize=15, fontweight="bold", pad=12)

    def box(x, y, w, h, title, lines, header_color="#1f4e78"):
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08", linewidth=1.5, edgecolor=header_color, facecolor="#f8fafc")
        ax.add_patch(rect)
        hdr = patches.FancyBboxPatch((x, y + h - 0.55), w, 0.55, boxstyle="round,pad=0.08", linewidth=0, facecolor=header_color)
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - 0.28, title, color="white", fontsize=11, fontweight="bold", ha="center", va="center")
        for idx, line in enumerate(lines):
            ax.text(x + 0.16, y + h - 0.85 - idx * 0.34, line, color="#1e293b", fontsize=9.2, ha="left", va="center")

    box(3.75, 1.5, 3.5, 3.5, "FACT_BASKET_LINES", [
        "PK  LineKey",
        "FK  BasketID -> Dim_Basket",
        "FK  ProductID -> Dim_Product",
        "FK  DateKey -> Dim_Date",
        "    Quantity (deduped)",
        "    UnitPrice, LineTotal",
    ], "#0f766e")

    box(0.3, 3.5, 2.8, 2.4, "DIM_BASKET", [
        "PK  BasketID",
        "    CustomerID",
        "    StoreChannel",
        "    DistinctItems, Total",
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
    ax.annotate("", xy=(3.15, 4.6), xytext=(3.75, 3.8), arrowprops=arrow_kw)
    ax.annotate("", xy=(3.15, 1.8), xytext=(3.75, 2.5), arrowprops=arrow_kw)
    ax.annotate("", xy=(7.85, 3.3), xytext=(7.25, 3.3), arrowprops=arrow_kw)

    fig.tight_layout()
    fig.savefig(out_path, dpi=180)
    plt.close(fig)


def main() -> None:
    """Generate Star Schema, Top-10 Lift/Support chart, and Pair Co-Occurrence Heatmap."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    top10 = pd.read_csv(TABLES_DIR / "mba_top10_item_pairs.csv")
    all_pairs = pd.read_csv(TABLES_DIR / "mba_all_pairs_sql_python_parity.csv")

    draw_star_schema(CHARTS_DIR / "er_star_schema.png")

    # Chart 1: Top 10 Item Pairs by Lift & Support
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    bars = sns.barplot(data=top10, x="Lift", y="PairLabel", hue="PairLabel", palette="magma", legend=False, ax=ax)
    ax.axvline(1.0, color="#64748b", linestyle="--", linewidth=1.2, label="Random Baseline (Lift = 1.0)")
    ax.set_title("Top 10 Product Pairs by Lift (with Support & Pair Count)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Lift")
    ax.set_ylabel("")
    for p, (_, row) in zip(bars.patches, top10.iterrows()):
        w = p.get_width()
        ax.text(
            w + 0.04, p.get_y() + p.get_height() / 2,
            f"Lift={w:.2f} | Sup={row['Support']:.3f} | n={int(row['Python_PairCount'])}",
            va="center", fontsize=8.5,
        )
    ax.set_xlim(0, top10["Lift"].max() * 1.38)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "mba_top10_pairs_lift.png", dpi=180)
    plt.close(fig)

    # Chart 2: Pair Co-Occurrence Matrix Heatmap for Top 12 Most Frequent Items
    top_items = pd.unique(top10[["ProductA", "ProductB"]].values.ravel())[:12]
    sub = all_pairs[all_pairs["ProductA"].isin(top_items) & all_pairs["ProductB"].isin(top_items)]
    mat = pd.DataFrame(0, index=top_items, columns=top_items, dtype=int)
    for _, r in sub.iterrows():
        mat.loc[r["ProductA"], r["ProductB"]] = int(r["Python_PairCount"])
        mat.loc[r["ProductB"], r["ProductA"]] = int(r["Python_PairCount"])

    fig, ax = plt.subplots(figsize=(9.5, 7.5))
    sns.heatmap(mat, annot=True, fmt="d", cmap="YlGnBu", linewidths=0.5, ax=ax)
    ax.set_title("Product Pair Co-Occurrence Matrix (Verified SQL = Python Counts)", fontsize=12.5, fontweight="bold")
    plt.xticks(rotation=35, ha="right")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "mba_pair_matrix_heatmap.png", dpi=180)
    plt.close(fig)

    # Chart 3: Support vs Confidence Bubble Chart (Size = Lift)
    fig, ax = plt.subplots(figsize=(9, 5.2))
    plot_df = all_pairs[~all_pairs["InvolvesRareItem"]].copy()
    sns.scatterplot(
        data=plot_df, x="Support", y="MaxConfidence", size="Lift", hue="Lift",
        sizes=(25, 260), palette="viridis", alpha=0.8, ax=ax
    )
    ax.set_title("Association Rules: Support vs. Max Confidence (Bubble Size/Color = Lift)", fontweight="bold")
    ax.set_xlabel("Pair Support")
    ax.set_ylabel("Max Directional Confidence")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "mba_support_confidence_scatter.png", dpi=180)
    plt.close(fig)

    print(f"[CHARTS] Saved Star Schema + 3 MBA charts to {CHARTS_DIR}")


if __name__ == "__main__":
    main()
