import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

df = pd.read_csv("nepal_public_gbv_indicators.csv")

# Styling palette (institutional navy, slate, teal, coral)
NAVY = "#1F4E78"
TEAL = "#2E8B8B"
CORAL = "#C85A53"
SLATE = "#4A5568"
LIGHT_BG = "#F7F9FC"

plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CBD5E0"
plt.rcParams["axes.linewidth"] = 0.8

police_df = df[df["Dataset"] == "Nepal_Police_2025"].sort_values("Value", ascending=True)
ndhs_df = df[df["Dataset"] == "NDHS_2022"].sort_values("Value", ascending=True)
ocmc_df = df[df["Dataset"] == "OCMC_Trends"].sort_values("Value", ascending=True)

def plot_police(ax):
    bars = ax.barh(police_df["Subgroup"], police_df["Value"], color=NAVY, height=0.6)
    ax.set_title("Nepal Police Reported GBV Cases (N = 21,465)", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    ax.set_xlabel("Reported Cases", fontsize=9, color=SLATE)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 250, bar.get_y() + bar.get_height()/2, f"{int(w):,}", va="center", fontsize=8.5, color=SLATE, fontweight="bold")
    ax.set_xlim(0, police_df["Value"].max() * 1.18)

def plot_ndhs(ax):
    colors = [CORAL if "Never Sought" in s else TEAL for s in ndhs_df["Subgroup"]]
    bars = ax.barh(ndhs_df["Subgroup"], ndhs_df["Value"], color=colors, height=0.6)
    ax.set_title("NDHS 2022: GBV Prevalence & Help-Seeking (%)", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    ax.set_xlabel("Percentage of Women (Age 15-49)", fontsize=9, color=SLATE)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 1.2, bar.get_y() + bar.get_height()/2, f"{w:.1f}%", va="center", fontsize=8.5, color=SLATE, fontweight="bold")
    ax.set_xlim(0, 75)

def plot_ocmc(ax):
    bars = ax.barh(ocmc_df["Subgroup"], ocmc_df["Value"], color="#3B7A9E", height=0.55)
    ax.set_title("Provincial OCMC Referral Pathways (%)", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    ax.set_xlabel("Share of Referrals (%)", fontsize=9, color=SLATE)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 1.0, bar.get_y() + bar.get_height()/2, f"{w:.0f}%", va="center", fontsize=8.5, color=SLATE, fontweight="bold")
    ax.set_xlim(0, 60)

# 1. Export 3 Standalone Charts for GitHub / Presentations
for filename, plot_fn in [
    ("chart_1_police_cases.png", plot_police),
    ("chart_2_ndhs_prevalence.png", plot_ndhs),
    ("chart_3_ocmc_referrals.png", plot_ocmc),
]:
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=200)
    plot_fn(ax)
    plt.tight_layout()
    fig.savefig(filename, bbox_inches="tight")
    plt.close(fig)

# 2. Export 1-Page Context Fact-Sheet (A4 Landscape Layout)
fig = plt.figure(figsize=(11.69, 8.27), dpi=200, facecolor="white")
gs = gridspec.GridSpec(3, 2, height_ratios=[0.9, 2.2, 2.2], hspace=0.45, wspace=0.35)

# Header Banner
fig.text(0.05, 0.94, "NEPAL GBV CONTEXT FACT-SHEET & INDICATOR BRIEF", fontsize=16, fontweight="bold", color=NAVY)
fig.text(0.05, 0.905, "Public Baseline Context for Municipal GBVIMS / SIMS Operations (Mechinagar PIU Prototype)", fontsize=10, color=SLATE)

# KPI Cards (Top Row)
kpis = [
    ("21,465", "Total GBV Cases Reported\n(Nepal Police, 2025)"),
    ("23.8%", "Lifetime Physical/Sexual\nViolence (NDHS 2022)"),
    ("61.3%", "Survivors Who Never\nSought Help (NDHS 2022)"),
    ("48%", "OCMC Cases Referred\nvia Police WCSC"),
]
for i, (num, label) in enumerate(kpis):
    x_pos = 0.05 + i * 0.23
    box = plt.Rectangle((x_pos, 0.77), 0.21, 0.11, transform=fig.transFigure, facecolor=LIGHT_BG, edgecolor="#CBD5E0", linewidth=1)
    fig.patches.append(box)
    fig.text(x_pos + 0.105, 0.84, num, fontsize=15, fontweight="bold", color=CORAL if i == 2 else NAVY, ha="center")
    fig.text(x_pos + 0.105, 0.785, label, fontsize=8, color=SLATE, ha="center")

# Charts Grid
ax1 = fig.add_subplot(gs[1, :])
plot_police(ax1)

ax2 = fig.add_subplot(gs[2, 0])
plot_ndhs(ax2)

ax3 = fig.add_subplot(gs[2, 1])
plot_ocmc(ax3)

# Footer / Citations
fig.text(
    0.05, 0.02,
    "Sources: Nepal Police Annual GBV Fact Sheet (2025); Nepal Demographic and Health Survey (NDHS 2022, MoHP/New ERA/ICF); Provincial Hospital OCMC Studies. "
    "Note: Aggregated public statistics only; zero individual-level survivor data.",
    fontsize=7.5, color=SLATE, style="italic"
)

plt.subplots_adjust(left=0.22, right=0.95, top=0.72, bottom=0.09)
fig.savefig("Nepal_GBV_Context_FactSheet.pdf", bbox_inches="tight")
fig.savefig("Nepal_GBV_Context_FactSheet.png", bbox_inches="tight")
plt.close(fig)

print("Generated 3 PNG charts + Nepal_GBV_Context_FactSheet.pdf and .png")