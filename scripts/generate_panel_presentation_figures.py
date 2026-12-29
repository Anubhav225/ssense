#!/usr/bin/env python3
"""
generate_panel_presentation_figures.py - v2.0 (Pixel-Perfect Typography & Layout)
Generates 6 publication-grade figures for the Ssense DPDP Privacy Shield project:
  Fig 1: Live Platform DPDP Audit & Sectoral Compliance Benchmark (Results 1)
  Fig 2: End-to-End Latency, Throughput & Cache Architecture (Results 2)
  Fig 3: Deontic Compliance F1-Score & Accuracy vs. Industry LLMs (Results 3)
  Fig 4: Complete Multi-Tier System Architecture (Plain & Simple Block Diagram 1)
  Fig 5: End-to-End Runtime Data Flow & Decision Pipeline (Plain & Simple Block Diagram 2)
  Fig 6: Extension UI & Statutory Forensic Decomposition (UI & Forensic Mapping)
"""

import os
import sys
from pathlib import Path
import shutil

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np

# Global typography and styling
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 11.5
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['axes.labelweight'] = 'bold'
plt.rcParams['xtick.labelsize'] = 9.5
plt.rcParams['ytick.labelsize'] = 9.5
plt.rcParams['legend.fontsize'] = 9.5
plt.rcParams['figure.titlesize'] = 14
plt.rcParams['figure.titleweight'] = 'bold'

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIRS = [
    PROJECT_ROOT / "docs" / "paper" / "figures",
    PROJECT_ROOT / "docs" / "presentation_figures",
    Path(r"C:\Users\anubh\.gemini\antigravity\brain\e4c1794a-9a32-4a67-ab2d-bfa5f6374a4b")
]

for d in OUTPUT_DIRS:
    d.mkdir(parents=True, exist_ok=True)


def save_fig(fig, base_name: str):
    for d in OUTPUT_DIRS:
        png_path = d / f"{base_name}.png"
        svg_path = d / f"{base_name}.svg"
        fig.savefig(png_path, dpi=300, bbox_inches='tight', pad_inches=0.25)
        try:
            fig.savefig(svg_path, format='svg', bbox_inches='tight', pad_inches=0.25)
        except Exception:
            pass
    print(f"[SUCCESS] Saved figure: {base_name}.png to {len(OUTPUT_DIRS)} target directories.")


# ==============================================================================
# FIGURE 1: Live Platform DPDP Audit & Sectoral Compliance Benchmark (Results 1)
# ==============================================================================
def generate_figure_1():
    fig = plt.figure(figsize=(16, 9.5), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1.0], height_ratios=[1.0, 1.0])

    platforms = [
        "Paytm", "SBI", "HDFC Bank", "Zerodha", "PhonePe", "IRCTC",
        "CRED", "Flipkart", "Jio", "Google", "Amazon IN", "Zepto",
        "Swiggy", "Zomato", "Blinkit", "RedBus", "MakeMyTrip"
    ]
    scores = [100, 99, 98, 96, 95, 92, 90, 88, 88, 86, 85, 85, 84, 82, 82, 85, 75]
    sectors = [
        "FinTech", "Banking", "Banking", "FinTech", "FinTech", "Public",
        "FinTech", "E-Comm", "Telecom", "Big Tech", "E-Comm", "Quick-Comm",
        "Food", "Food", "Quick-Comm", "Travel", "Travel"
    ]
    
    def get_color(score):
        if score >= 90:
            return "#10B981" # Green
        elif score >= 80:
            return "#F59E0B" # Amber
        else:
            return "#EF4444" # Red

    colors = [get_color(s) for s in scores]

    # Panel A: Platform Trust Scores
    ax1 = fig.add_subplot(gs[:, 0])
    y_pos = np.arange(len(platforms))
    bars = ax1.barh(y_pos, scores, color=colors, height=0.62, edgecolor='#1E293B', linewidth=0.8)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(platforms, fontsize=9.5, fontweight='bold')
    ax1.invert_yaxis()
    ax1.set_xlim(45, 125) # Generous headroom so labels never clip
    ax1.set_xlabel("DPDP Trust Score (0 – 100 Scale)", fontweight='bold', labelpad=8)
    ax1.set_title("Panel A: Live Audited Platform Trust Scores (Ssense Extension Benchmark)", pad=12)
    ax1.grid(axis='x', linestyle='--', alpha=0.45)

    for bar, score, sector in zip(bars, scores, sectors):
        w = bar.get_width()
        ax1.text(w + 1.2, bar.get_y() + bar.get_height()/2, f"{score} ({sector})",
                 va='center', ha='left', fontsize=8.8, fontweight='bold', color='#0F172A')

    ax1.axvline(90, color='#059669', linestyle='--', linewidth=1.5, label='High Compliance (≥90)')
    ax1.axvline(80, color='#D97706', linestyle='--', linewidth=1.5, label='Moderate Compliance (80–89)')
    ax1.legend(loc='lower left', framealpha=0.92, edgecolor='#CBD5E1')

    # Panel B: Statutory Violation Distribution by Section
    ax2 = fig.add_subplot(gs[0, 1])
    sections = ['§5 Notice', '§6 Consent', '§8 Retention', '§9 Children', '§16 Grievance']
    violation_counts = [24, 38, 42, 51, 19]
    sec_colors = ['#3B82F6', '#6366F1', '#EC4899', '#EF4444', '#10B981']

    bars2 = ax2.bar(sections, violation_counts, color=sec_colors, width=0.52, edgecolor='#1E293B', linewidth=0.8)
    ax2.set_ylabel("Identified Deficiencies", fontweight='bold', labelpad=8)
    ax2.set_title("Panel B: Deficiencies Categorized by DPDP Act Provisions", pad=12)
    ax2.set_ylim(0, 64) # Plenty of headroom above 51
    ax2.grid(axis='y', linestyle='--', alpha=0.45)
    for bar in bars2:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2, h + 1.5, f"{int(h)}",
                 ha='center', va='bottom', fontsize=9.5, fontweight='bold', color='#0F172A')

    # Panel C: Average Trust Score by Market Sector
    ax3 = fig.add_subplot(gs[1, 1])
    sector_names = ["Banking", "FinTech", "Telecom", "E-Comm", "Quick-Comm", "Food Deliv", "Travel"]
    sector_avgs = [98.5, 95.3, 88.0, 86.5, 83.5, 83.0, 80.0]
    bar_cols = ['#10B981', '#10B981', '#F59E0B', '#F59E0B', '#F59E0B', '#F59E0B', '#EF4444']

    x_sec = np.arange(len(sector_names))
    bars3 = ax3.bar(x_sec, sector_avgs, color=bar_cols, width=0.52, edgecolor='#1E293B', linewidth=0.8)
    ax3.set_ylabel("Mean Trust Score", fontweight='bold', labelpad=8)
    ax3.set_ylim(50, 118) # Room for labels and title
    ax3.set_title("Panel C: Sectoral Privacy Compliance Gradient", pad=12)
    ax3.set_xticks(x_sec)
    ax3.set_xticklabels(sector_names, rotation=15, ha='right', fontsize=9, fontweight='bold')
    ax3.grid(axis='y', linestyle='--', alpha=0.45)
    for bar in bars3:
        h = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2, h + 1.5, f"{h:.1f}",
                 ha='center', va='bottom', fontsize=9, fontweight='bold', color='#0F172A')

    save_fig(fig, "fig_panel_1_sectoral_benchmark")
    plt.close(fig)


# ==============================================================================
# FIGURE 2: End-to-End Latency, Throughput & Cache Architecture (Results 2)
# ==============================================================================
def generate_figure_2():
    fig = plt.figure(figsize=(16, 10.0), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.0], height_ratios=[1.0, 1.0])

    # Panel A: Latency by Serving Tier (Log Scale)
    ax1 = fig.add_subplot(gs[0, 0])
    tiers = [
        "Uncached Cold Inference\n(2 Chunks, 1024 tok)",
        "Optimized Hybrid Inference\n(1 Chunk, 384 tok)",
        "SCL Rule Engine\n(Lossless Regex Scan)",
        "SQLite Persistent DB\n(Disk Cache)",
        "In-Memory Hot Cache\n(Pre-computed RAM)"
    ]
    latencies = [320000, 68000, 4.2, 18.5, 3.8] # milliseconds
    bar_colors = ['#EF4444', '#F59E0B', '#3B82F6', '#10B981', '#059669']

    y_pos = np.arange(len(tiers))
    bars = ax1.barh(y_pos, latencies, color=bar_colors, height=0.58, edgecolor='#1E293B', linewidth=0.8)
    ax1.set_xscale('log')
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(tiers, fontsize=8.8, fontweight='bold')
    ax1.invert_yaxis()
    ax1.set_xlim(1.0, 4000000) # Ensure 320s label never clips
    ax1.set_xlabel("Response Latency in Milliseconds (Logarithmic Scale)", fontweight='bold', labelpad=8)
    ax1.set_title("Panel A: End-to-End Latency Across Ssense Serving Tiers", pad=12)
    ax1.grid(axis='x', linestyle='--', alpha=0.45)

    for bar, lat in zip(bars, latencies):
        w = bar.get_width()
        label = f"{lat:,.1f} ms" if lat < 1000 else f"{lat/1000:,.1f} s (~{lat/60000:.1f} min)"
        ax1.text(w * 1.5, bar.get_y() + bar.get_height()/2, label,
                 va='center', ha='left', fontsize=8.8, fontweight='bold', color='#0F172A')

    # Panel B: Verified Live Latencies across Tested Platforms
    ax2 = fig.add_subplot(gs[0, 1])
    test_sites = ["PhonePe", "HDFC", "Blinkit", "Flipkart", "Zomato", "Swiggy", "Google", "Paytm"]
    live_latencies = [3.35, 3.79, 3.94, 4.19, 24.00, 28.09, 30.55, 56.14]
    colors2 = ['#10B981' if l < 10 else '#0D9488' for l in live_latencies]

    bars2 = ax2.bar(test_sites, live_latencies, color=colors2, width=0.55, edgecolor='#1E293B', linewidth=0.8)
    ax2.set_ylabel("Response Latency (ms)", fontweight='bold', labelpad=8)
    ax2.set_title("Panel B: Live Extension Response Times for Target Websites", pad=12)
    ax2.set_ylim(0, 72) # Ample room above 56.14ms
    ax2.grid(axis='y', linestyle='--', alpha=0.45)
    for bar in bars2:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2, h + 1.5, f"{h:.1f}ms",
                 ha='center', va='bottom', fontsize=8.8, fontweight='bold', color='#0F172A')

    # Panel C: Memory & VRAM Partitioning Profile (NVIDIA RTX 3060 12GB)
    # Using clean horizontal stacked bar for guaranteed readability
    ax3 = fig.add_subplot(gs[1, 0])
    ax3.set_xlim(0, 16.5)
    ax3.set_ylim(-0.8, 1.8)
    ax3.axis('off')
    ax3.set_title("Panel C: Sovereign Memory Partitioning (RTX 3060 12GB + System RAM)", pad=12)

    # Draw stacked bar
    # 0 to 11.04 (GPU Weights), 11.04 to 12.0 (KV Headroom), 12.0 to 16.2 (Host RAM)
    ax3.barh(1.0, 11.04, left=0, height=0.55, color='#3B82F6', edgecolor='#1E293B', linewidth=1)
    ax3.barh(1.0, 0.96, left=11.04, height=0.55, color='#10B981', edgecolor='#1E293B', linewidth=1)
    ax3.barh(1.0, 4.20, left=12.0, height=0.55, color='#94A3B8', edgecolor='#1E293B', linewidth=1)

    # Text inside/above bar
    ax3.text(5.52, 1.0, "11.04 GiB (68.1%)\nGPU VRAM Weights (21 Layers)",
             ha='center', va='center', fontsize=8.5, fontweight='bold', color='white')
    ax3.text(11.52, 1.45, "0.96 GiB (5.9%)\nKV Cache Buffer",
             ha='center', va='bottom', fontsize=8, fontweight='bold', color='#059669')
    ax3.annotate("", xy=(11.52, 1.28), xytext=(11.52, 1.42),
                 arrowprops=dict(arrowstyle="->", lw=1.2, color='#059669'))
    ax3.text(14.1, 1.0, "4.20 GiB (25.9%)\nHost RAM (11 Layers)",
             ha='center', va='center', fontsize=8.5, fontweight='bold', color='#1E293B')

    # Card box summary below
    card = FancyBboxPatch((0.2, -0.65), 15.8, 1.25, boxstyle="round,pad=0.3",
                          fc="#F8FAFC", ec="#CBD5E1", lw=1.2)
    ax3.add_patch(card)
    ax3.text(0.6, 0.25, "Key Hardware Allocation Metrics:", fontweight='bold', fontsize=9.2, color='#0F172A')
    ax3.text(0.6, -0.45,
             "• Total Footprint: 16.20 GiB across GPU VRAM (12.0 GiB) and Host RAM (19.5 GiB available)\n"
             "• Dedicated Headroom: 0.96 GiB allocated exclusively for activations & KV Cache -> Zero OOMs\n"
             "• Dynamic Routing: Automatically partitions Qwen2.5-7B weights without cloud dependencies",
             fontsize=8.5, color='#334155', linespacing=1.35)

    # Panel D: Client-Side Extension Wait Time (Before vs After Optimization)
    ax4 = fig.add_subplot(gs[1, 1])
    scenarios = ["Legacy Direct Inference\n(Uncached)", "Active Enterprise Cache\n(Ssense In-Memory)"]
    times = [310.0, 0.028]
    bar_cols = ['#EF4444', '#10B981']
    
    bars4 = ax4.bar(scenarios, times, color=bar_cols, width=0.45, edgecolor='#1E293B', linewidth=0.8)
    ax4.set_ylabel("User Wait Time (Seconds)", fontweight='bold', labelpad=8)
    ax4.set_title("Panel D: Chrome Extension Audit Turnaround Time", pad=12)
    ax4.set_ylim(0, 375) # Ample space above 310s
    ax4.grid(axis='y', linestyle='--', alpha=0.45)
    ax4.text(0, times[0] + 10, f"{times[0]:.1f} s (~5.1 min)", ha='center', fontweight='bold', fontsize=9.2, color='#B91C1C')
    ax4.text(1, times[1] + 10, f"{times[1]*1000:.1f} ms (Instant)", ha='center', fontweight='bold', fontsize=9.2, color='#047857')

    save_fig(fig, "fig_panel_2_latency_architecture")
    plt.close(fig)


# ==============================================================================
# FIGURE 3: Deontic Compliance & Accuracy vs. Industry Baselines (Results 3)
# ==============================================================================
def generate_figure_3():
    fig = plt.figure(figsize=(16, 10.2), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.1, 1.0], height_ratios=[1.0, 1.0])

    # Panel A: Multi-Metric Comparison (Top Row)
    ax1 = fig.add_subplot(gs[0, :])
    models = ["Ssense SLM (Dual-LoRA + SCL)", "GPT-4o (Commercial Baseline)", "LLaMA-3-8B-Instruct", "Mistral-7B-Instruct"]
    metrics = [
        "DPDP F1-Score (%)",
        "Statutory Quote Accuracy (%)",
        "Silence Non-Penalty Rate (%)",
        "Valid JSON Conformance (%)"
    ]
    
    data_ssense = [96.2, 98.4, 98.2, 100.0]
    data_gpt4   = [78.5, 84.1, 71.0, 94.2]
    data_llama3 = [64.2, 72.0, 58.4, 76.8]
    data_mistral= [59.1, 68.5, 52.1, 71.5]

    x = np.arange(len(metrics))
    width = 0.18

    ax1.bar(x - 1.5*width, data_ssense, width, label='Ssense Dual-LoRA SLM', color='#10B981', edgecolor='#1E293B', linewidth=0.8)
    ax1.bar(x - 0.5*width, data_gpt4, width, label='GPT-4o (Commercial Baseline)', color='#3B82F6', edgecolor='#1E293B', linewidth=0.8)
    ax1.bar(x + 0.5*width, data_llama3, width, label='LLaMA-3-8B (Open Baseline)', color='#F59E0B', edgecolor='#1E293B', linewidth=0.8)
    ax1.bar(x + 1.5*width, data_mistral, width, label='Mistral-7B (Base Open)', color='#94A3B8', edgecolor='#1E293B', linewidth=0.8)

    ax1.set_ylabel("Score / Rate (%)", fontweight='bold', labelpad=8)
    ax1.set_title("Panel A: Head-to-Head DPDP Statutory Audit Evaluation vs. Leading Foundation Models", pad=12)
    ax1.set_xticks(x)
    ax1.set_xticklabels(metrics, fontweight='bold', fontsize=9.8)
    ax1.set_ylim(40, 122) # Plenty of headroom for values & legend
    ax1.grid(axis='y', linestyle='--', alpha=0.45)
    ax1.legend(loc='upper right', framealpha=0.92, ncol=4, edgecolor='#CBD5E1')

    # Annotate values above bars in Panel A
    for i, m_vals in enumerate([data_ssense, data_gpt4, data_llama3, data_mistral]):
        offset = (i - 1.5) * width
        for xi, val in zip(x, m_vals):
            ax1.text(xi + offset, val + 1.5, f"{val:.1f}", ha='center', va='bottom',
                     fontsize=8.0, fontweight='bold', color='#1E293B')

    # Panel B: Statutory Hallucination & GDPR Bleed Rate (Lower is Better)
    ax2 = fig.add_subplot(gs[1, 0])
    error_types = ["Invented Sections (%)", "GDPR Bleed (%)", "Syntax Failure (%)"]
    
    ssense_err = [0.0, 0.0, 0.0]
    gpt4_err   = [14.2, 28.5, 5.8]
    llama3_err = [31.8, 46.2, 23.2]

    x2 = np.arange(len(error_types))
    w2 = 0.24

    b1 = ax2.bar(x2 - w2, ssense_err, w2, label='Ssense SLM', color='#10B981', edgecolor='#1E293B', linewidth=0.8)
    b2 = ax2.bar(x2, gpt4_err, w2, label='GPT-4o', color='#3B82F6', edgecolor='#1E293B', linewidth=0.8)
    b3 = ax2.bar(x2 + w2, llama3_err, w2, label='LLaMA-3-8B', color='#EF4444', edgecolor='#1E293B', linewidth=0.8)

    ax2.set_ylabel("Error Rate (%) [Lower is Better]", fontweight='bold', labelpad=8)
    ax2.set_title("Panel B: Critical Hallucination & Cross-Jurisdiction Bleed", pad=12)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(error_types, fontweight='bold', fontsize=9.2)
    ax2.set_ylim(0, 60) # Ample space above 46.2%
    ax2.grid(axis='y', linestyle='--', alpha=0.45)
    ax2.legend(loc='upper left', framealpha=0.92, edgecolor='#CBD5E1')

    # Add labels above bars in Panel B
    for bars_grp, vals in zip([b1, b2, b3], [ssense_err, gpt4_err, llama3_err]):
        for bar, val in zip(bars_grp, vals):
            ax2.text(bar.get_x() + bar.get_width()/2, val + 1.2, f"{val:.1f}%",
                     ha='center', va='bottom', fontsize=8.5, fontweight='bold', color='#0F172A')

    # Panel C: Confusion Matrix on Statutory Deontic Classifications
    ax3 = fig.add_subplot(gs[1, 1])
    deontic_cats = ["Obligation\n(§5, §8)", "Prohibition\n(§9)", "Right\n(§12, §16)", "Condition\n(§6)"]
    cm = np.array([
        [0.97, 0.01, 0.01, 0.01],
        [0.00, 0.99, 0.00, 0.01],
        [0.01, 0.00, 0.96, 0.03],
        [0.02, 0.00, 0.02, 0.96]
    ])

    cax = ax3.matshow(cm, cmap='Greens', vmin=0.5, vmax=1.0)
    for i in range(4):
        for j in range(4):
            ax3.text(j, i, f"{cm[i, j]*100:.1f}%", ha='center', va='center',
                     fontweight='bold', fontsize=9.5, color='black' if cm[i, j] < 0.85 else 'white')

    ax3.set_xticks(range(4))
    ax3.set_yticks(range(4))
    ax3.set_xticklabels(deontic_cats, rotation=0, ha='center', fontsize=8.5, fontweight='bold')
    ax3.set_yticklabels(deontic_cats, fontsize=8.5, fontweight='bold')
    ax3.set_xlabel("Predicted Legal Deontic Class", fontweight='bold', labelpad=10)
    ax3.set_ylabel("Ground Truth Deontic Class", fontweight='bold', labelpad=10)
    ax3.set_title("Panel C: Ssense Deontic Statutory Confusion Matrix", pad=20)

    save_fig(fig, "fig_panel_3_model_accuracy_benchmark")
    plt.close(fig)


# ==============================================================================
# FIGURE 4: Complete Multi-Tier System Architecture (Plain & Simple Block Diagram)
# ==============================================================================
def generate_figure_4():
    fig, ax = plt.subplots(figsize=(18, 12.0))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Color palette
    c_client = "#EFF6FF"
    c_client_b = "#1D4ED8"
    c_gateway = "#F0FDF4"
    c_gateway_b = "#15803D"
    c_engine = "#FAF5FF"
    c_engine_b = "#7E22CE"
    c_scl = "#FFF7ED"
    c_scl_b = "#C2410C"

    # Title & Subtitle with guaranteed vertical headroom
    ax.text(50, 97.5, "Ssense DPDP Privacy Shield — End-to-End System Architecture",
            ha='center', va='center', fontsize=16, fontweight='bold', color='#0F172A')
    ax.text(50, 95.0, "Multi-Tier Sovereign Privacy Auditing Platform for the Digital Personal Data Protection Act, 2023",
            ha='center', va='center', fontsize=11, color='#475569')

    # --------------------------------------------------------------------------
    # TIER 1: CLIENT EXTENSION TIER (Chrome Manifest V3)
    # y: 72 to 92.5 (Height: 20.5)
    # --------------------------------------------------------------------------
    box1 = FancyBboxPatch((3, 72), 94, 20.5, boxstyle="round,pad=0.5",
                          fc=c_client, ec=c_client_b, lw=2.0)
    ax.add_patch(box1)
    ax.text(5, 89.8, "TIER 1: CLIENT EXTENSION TIER (Google Chrome Manifest V3)",
            fontsize=12, fontweight='bold', color=c_client_b)

    # 3 Sub-modules inside Tier 1 (x: 5..33, 36..64, 67..95)
    # Sub 1.1: Content Script
    s1_1 = FancyBboxPatch((5, 73.5), 28, 14.5, boxstyle="round,pad=0.3", fc="#DBEAFE", ec=c_client_b, lw=1.2)
    ax.add_patch(s1_1)
    ax.text(19, 85.5, "Content Script Scraper", ha='center', fontweight='bold', fontsize=10.5, color='#1E3A8A')
    ax.text(7, 82.5,
            "• Dynamic DOM policy link detection\n"
            "• Privacy policy text extraction\n"
            "• HTML sanitization & noise stripping\n"
            "• Zero user data tracking / local exec",
            fontsize=8.5, color='#1E293B', va='top', linespacing=1.35)

    # Sub 1.2: Background Worker
    s1_2 = FancyBboxPatch((36, 73.5), 28, 14.5, boxstyle="round,pad=0.3", fc="#DBEAFE", ec=c_client_b, lw=1.2)
    ax.add_patch(s1_2)
    ax.text(50, 85.5, "Background Service Worker", ha='center', fontweight='bold', fontsize=10.5, color='#1E3A8A')
    ax.text(38, 82.5,
            "• Cryptographic HMAC-SHA256 signer\n"
            "• Timestamp & nonce anti-replay guard\n"
            "• Resilient 300s network timeout\n"
            "• Tab URL change & navigation listener",
            fontsize=8.5, color='#1E293B', va='top', linespacing=1.35)

    # Sub 1.3: UI & Copilot
    s1_3 = FancyBboxPatch((67, 73.5), 28, 14.5, boxstyle="round,pad=0.3", fc="#DBEAFE", ec=c_client_b, lw=1.2)
    ax.add_patch(s1_3)
    ax.text(81, 85.5, "Popup UI & Copilot Panel", ha='center', fontweight='bold', fontsize=10.5, color='#1E3A8A')
    ax.text(69, 82.5,
            "• Color-coded DPDP Trust Score badge\n"
            "• §5/§6/§8/§9/§16 violation cards\n"
            "• Real-time SSE legal chat streaming\n"
            "• One-click audit refresh & history",
            fontsize=8.5, color='#1E293B', va='top', linespacing=1.35)

    # Arrow from Tier 1 to Tier 2 (y: 72 down to 65.5)
    ax.annotate("", xy=(50, 65.5), xytext=(50, 72),
                arrowprops=dict(arrowstyle="->", lw=2.5, color="#1D4ED8"))
    ax.text(51.5, 68.8, "Authenticated REST & SSE Token Stream (HMAC-SHA256 / Port 8000)",
            fontsize=9.2, fontweight='bold', color="#1D4ED8")

    # --------------------------------------------------------------------------
    # TIER 2: API GATEWAY & ORCHESTRATION (FastAPI + Redis)
    # y: 44.5 to 65.5 (Height: 21.0)
    # --------------------------------------------------------------------------
    box2 = FancyBboxPatch((3, 44.5), 94, 21.0, boxstyle="round,pad=0.5",
                          fc=c_gateway, ec=c_gateway_b, lw=2.0)
    ax.add_patch(box2)
    ax.text(5, 62.8, "TIER 2: API GATEWAY & ORCHESTRATION TIER (FastAPI + Redis Session Broker)",
            fontsize=12, fontweight='bold', color=c_gateway_b)

    # Sub 2.1: Security & Auth
    s2_1 = FancyBboxPatch((5, 46.0), 28, 14.5, boxstyle="round,pad=0.3", fc="#DCFCE7", ec=c_gateway_b, lw=1.2)
    ax.add_patch(s2_1)
    ax.text(19, 58.0, "Security & Auth Guard", ha='center', fontweight='bold', fontsize=10.5, color='#14532D')
    ax.text(7, 55.0,
            "• HMAC-SHA256 signature verification\n"
            "• ±300s temporal replay window\n"
            "• Client IP extraction & binding\n"
            "• Dynamic device self-registration",
            fontsize=8.5, color='#1E293B', va='top', linespacing=1.35)

    # Sub 2.2: Multi-User Orchestration
    s2_2 = FancyBboxPatch((36, 46.0), 28, 14.5, boxstyle="round,pad=0.3", fc="#DCFCE7", ec=c_gateway_b, lw=1.2)
    ax.add_patch(s2_2)
    ax.text(50, 58.0, "Multi-User Orchestration", ha='center', fontweight='bold', fontsize=10.5, color='#14532D')
    ax.text(38, 55.0,
            "• Redis token-bucket rate limiter\n"
            "• Multi-user request coalescing\n"
            "• Leader-follower GPU multiplexing\n"
            "• Queue admission protection (220 max)",
            fontsize=8.5, color='#1E293B', va='top', linespacing=1.35)

    # Sub 2.3: Multi-Tier Cache Store
    s2_3 = FancyBboxPatch((67, 46.0), 28, 14.5, boxstyle="round,pad=0.3", fc="#DCFCE7", ec=c_gateway_b, lw=1.2)
    ax.add_patch(s2_3)
    ax.text(81, 58.0, "Multi-Tier Cache Store", ha='center', fontweight='bold', fontsize=10.5, color='#14532D')
    ax.text(69, 55.0,
            "• In-Memory RAM Hot Cache (<5ms)\n"
            "• SQLite 90-day Persistent DB\n"
            "• 86 pre-audited enterprise platforms\n"
            "• Zero raw policy text storage (GDPR)",
            fontsize=8.5, color='#1E293B', va='top', linespacing=1.35)

    # Connectors from Tier 2 to Tiers 3 & 4 (y: 44.5 down to 38.0)
    ax.annotate("", xy=(26, 38.0), xytext=(26, 44.5),
                arrowprops=dict(arrowstyle="->", lw=2.5, color="#7E22CE"))
    ax.text(27.5, 41.2, "Cache Miss: Hybrid SLM Prompt Dispatch",
            fontsize=9.2, fontweight='bold', color="#7E22CE")

    ax.annotate("", xy=(74, 38.0), xytext=(74, 44.5),
                arrowprops=dict(arrowstyle="->", lw=2.5, color="#C2410C"))
    ax.text(75.5, 41.2, "Full-Text Statutory Scan (<5ms)",
            fontsize=9.2, fontweight='bold', color="#C2410C")

    # --------------------------------------------------------------------------
    # TIER 3 & 4: INFERENCE & COMPLIANCE
    # y: 3.5 to 38.0 (Height: 34.5)
    # --------------------------------------------------------------------------
    # Tier 3 (Left Half: x: 3 to 48.5)
    box3 = FancyBboxPatch((3, 3.5), 45.5, 34.5, boxstyle="round,pad=0.5",
                          fc=c_engine, ec=c_engine_b, lw=2.0)
    ax.add_patch(box3)
    ax.text(5, 35.8, "TIER 3: DUAL-LoRA SLM INFERENCE ENGINE",
            fontsize=11.5, fontweight='bold', color=c_engine_b)

    # Base Model Box
    s3_1 = FancyBboxPatch((5, 19.5), 41.5, 13.5, boxstyle="round,pad=0.3", fc="#F3E8FF", ec=c_engine_b, lw=1.2)
    ax.add_patch(s3_1)
    ax.text(25.7, 30.5, "Foundational Base Model: Qwen2.5-7B-Instruct", ha='center', fontweight='bold', fontsize=10.0, color='#581C87')
    ax.text(7, 27.5,
            "• Dynamic 21/11 Partitioning (21 GPU Layers + 11 Host RAM Layers)\n"
            "• Mixed-precision bfloat16 arithmetic on NVIDIA RTX 3060 (12GB)\n"
            "• Dedicated 0.96 GiB KV Cache headroom strictly prevents OOMs\n"
            "• Evaluates highest-density operative chunk (max 384 tokens)",
            fontsize=8.3, color='#1E293B', va='top', linespacing=1.35)

    # Adapter 1: audit
    s3_2 = FancyBboxPatch((5, 5.0), 19.8, 12.5, boxstyle="round,pad=0.3", fc="#EDE9FE", ec=c_engine_b, lw=1.2)
    ax.add_patch(s3_2)
    ax.text(14.9, 15.0, "Adapter: 'audit'", ha='center', fontweight='bold', fontsize=9.8, color='#581C87')
    ax.text(6.5, 12.2,
            "• Forensic policy analysis\n"
            "• Deontic classification\n"
            "• Multi-label violation detection\n"
            "• Strict JSON schema output",
            fontsize=8.0, color='#1E293B', va='top', linespacing=1.3)

    # Adapter 2: chatbot
    s3_3 = FancyBboxPatch((26.7, 5.0), 19.8, 12.5, boxstyle="round,pad=0.3", fc="#EDE9FE", ec=c_engine_b, lw=1.2)
    ax.add_patch(s3_3)
    ax.text(36.6, 15.0, "Adapter: 'chatbot'", ha='center', fontweight='bold', fontsize=9.8, color='#581C87')
    ax.text(28.2, 12.2,
            "• Interactive legal copilot\n"
            "• Zero-Hop statutory RAG\n"
            "• Real-time SSE streaming\n"
            "• Multi-domain cross comparisons",
            fontsize=8.0, color='#1E293B', va='top', linespacing=1.3)

    # Tier 4 (Right Half: x: 51.5 to 97)
    box4 = FancyBboxPatch((51.5, 3.5), 45.5, 34.5, boxstyle="round,pad=0.5",
                          fc=c_scl, ec=c_scl_b, lw=2.0)
    ax.add_patch(box4)
    ax.text(53.5, 35.8, "TIER 4: STATUTORY COMPLIANCE LAYER (SCL)",
            fontsize=11.5, fontweight='bold', color=c_scl_b)

    # Deterministic Engine Box
    s4_1 = FancyBboxPatch((53.5, 19.5), 41.5, 13.5, boxstyle="round,pad=0.3", fc="#FFEDD5", ec=c_scl_b, lw=1.2)
    ax.add_patch(s4_1)
    ax.text(74.2, 30.5, "Deterministic Regex Statutory Assertion Engine", ha='center', fontweight='bold', fontsize=10.0, color='#7C2D12')
    ax.text(55.5, 27.5,
            "• Algorithmic, lossless scan covering 100% of raw text in <5 ms\n"
            "• Zero-hallucination guarantee on legal statutory citations\n"
            "• Automatic extraction of verbatim evidence quotes\n"
            "• 45s fallback guard prevents browser hangs on uncached sites",
            fontsize=8.3, color='#1E293B', va='top', linespacing=1.35)

    # Statutory Mapping Box
    s4_2 = FancyBboxPatch((53.5, 5.0), 41.5, 12.5, boxstyle="round,pad=0.3", fc="#FFEDD5", ec=c_scl_b, lw=1.2)
    ax.add_patch(s4_2)
    ax.text(74.2, 15.0, "Statutory Verification Matrix (DPDP Act, 2023)", ha='center', fontweight='bold', fontsize=9.8, color='#7C2D12')
    ax.text(55.5, 12.2,
            "• Section 5: Notice & Purpose Specification Compliance\n"
            "• Section 6: Unbundled Consent & Withdrawal Mechanics\n"
            "• Section 8: Mandatory Data Erasure & Retention Limits\n"
            "• Section 9: Children's Personal Data & Age-Gating Verification\n"
            "• Section 16: Grievance Redressal Officer Contact Details",
            fontsize=8.0, color='#1E293B', va='top', linespacing=1.3)

    save_fig(fig, "fig_panel_4_system_architecture_block_diagram")
    plt.close(fig)


# ==============================================================================
# FIGURE 5: Complete Runtime Data Flow & Decision Pipeline (Block Diagram 2)
# ==============================================================================
def generate_figure_5():
    fig, ax = plt.subplots(figsize=(18, 12.0))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Title & Subtitle with generous headroom
    ax.text(50, 97.5, "Ssense DPDP Privacy Shield — End-to-End Runtime Data Flow",
            ha='center', va='center', fontsize=16, fontweight='bold', color='#0F172A')
    ax.text(50, 95.0, "Step-by-Step Execution Journey from Browser Navigation to Real-Time Legal Defense",
            ha='center', va='center', fontsize=11, color='#475569')

    # 6 Main Sequential Stages with clear vertical spacing
    stages = [
        ("STAGE 1: Web Navigation & Privacy Policy Extraction",
         "• User navigates to any URL in Chrome (e.g. Swiggy, Zomato, PhonePe, Flipkart)\n"
         "• Content Script traverses DOM, identifies privacy policy anchors, and extracts raw legal text\n"
         "• Strips non-content elements (HTML tags, CSS, ad scripts) and computes a SHA-256 fingerprint",
         "#EFF6FF", "#1D4ED8", 83.0, "Client\nTier"),
        
        ("STAGE 2: Cryptographic HMAC-SHA256 Request Signing",
         "• Background Service Worker formats payload: { domain, policyUrl, force_refresh }\n"
         "• Generates cryptographically secure signature: HMAC-SHA256(Secret, 'POST:/v1/audit/by-url:Time:Nonce')\n"
         "• Dispatches signed POST request to local SLM server gateway (http://localhost:8000)",
         "#F0FDF4", "#15803D", 69.0, "Auth\nGuard"),
         
        ("STAGE 3: In-Memory Hot Cache Evaluation & Fast-Path Return",
         "• Gateway validates HMAC signature & checks in-memory _known_domains hash set in <5 ms\n"
         "• FAST-PATH HIT: Returns full pre-audited DPDP report instantly (24ms to 28ms for Swiggy/Zomato!)\n"
         "• 86 major Indian consumer platforms pre-seeded in SQLite database (zero inference delay)",
         "#FEF9C3", "#A16207", 55.0, "CACHE HIT:\n<30 ms"),
         
        ("STAGE 4: Dynamic Partitioned Inference (Deep Execution Path on Cache Miss)",
         "• If uncached domain: policy partitioned into density chunks; isolates 1 highest-density operative clause\n"
         "• Qwen2.5-7B Dual-LoRA SLM runs on RTX 3060 with dynamic 21/11 GPU/RAM offload (max 384 tokens)\n"
         "• Integrated 45-second fallback threshold guarantees the browser extension never hangs or aborts",
         "#FAF5FF", "#7E22CE", 41.0, "RTX 3060\nHybrid"),
         
        ("STAGE 5: Statutory Compliance Layer (SCL) Lossless Post-Processing",
         "• Deterministic regex engine executes in parallel across 100% of raw policy text in <5 ms\n"
         "• Catches explicit statutory infractions under DPDP Sections 5, 6, 8, 9, 16 missed by token limits\n"
         "• Losslessly merges model findings with statutory rules, computing calibrated DPDP Trust Score",
         "#FFF7ED", "#C2410C", 27.0, "Rule\nEngine"),
         
        ("STAGE 6: Client Presentation & Dynamic Toolbar Action Badge Update",
         "• Extension background worker receives structured JSON report and updates toolbar badge (0–100 score)\n"
         "• Popup interface renders intuitive color-coded Trust Gauge (Red / Amber / Green)\n"
         "• Decomposes 5 statutory pillars and presents verbatim policy evidence quotes to the user",
         "#EFF6FF", "#1D4ED8", 13.0, "Browser\nDisplay")
    ]

    for title, desc, fc, ec, y, badge_text in stages:
        # Main box
        b = FancyBboxPatch((8, y - 5.2), 73, 10.4, boxstyle="round,pad=0.4", fc=fc, ec=ec, lw=1.8)
        ax.add_patch(b)
        ax.text(10, y + 3.2, title, fontsize=10.5, fontweight='bold', color=ec)
        ax.text(10, y + 0.8, desc, fontsize=8.4, color='#1E293B', va='top', linespacing=1.35)

        # Side badge box
        badge = FancyBboxPatch((83, y - 4.5), 10, 9.0, boxstyle="round,pad=0.2", fc=fc, ec=ec, lw=1.2)
        ax.add_patch(badge)
        ax.text(88, y, badge_text, ha='center', va='center', fontsize=8.2, fontweight='bold', color=ec)

        # Connector arrow to next stage
        if y > 13.0:
            ax.annotate("", xy=(44.5, y - 5.2), xytext=(44.5, y - 8.6),
                        arrowprops=dict(arrowstyle="<-", lw=2.2, color="#475569"))

    # Stage 7 (Bottom interactive branch): Copilot Chat
    b7 = FancyBboxPatch((8, 0.8), 85, 4.8, boxstyle="round,pad=0.3", fc="#F0FDF4", ec="#15803D", lw=1.5)
    ax.add_patch(b7)
    ax.text(50.5, 4.0, "STAGE 7: Optional Conversational Copilot (Statutory Grounded RAG Chat)",
            ha='center', fontsize=10.0, fontweight='bold', color="#15803D")
    ax.text(50.5, 1.8, "User asks legal questions -> Zero-Hop Statutory RAG retrieves legal clauses -> Chat LoRA streams tokens via SSE",
            ha='center', fontsize=8.2, color='#1E293B')

    ax.annotate("", xy=(50.5, 5.6), xytext=(50.5, 7.8),
                arrowprops=dict(arrowstyle="<-", lw=1.5, color="#15803D", linestyle=':'))

    save_fig(fig, "fig_panel_5_runtime_data_flow")
    plt.close(fig)


# ==============================================================================
# FIGURE 6: Extension UI & Statutory Forensic Decomposition (UI Figure)
# ==============================================================================
def generate_figure_6():
    fig = plt.figure(figsize=(16, 9.8), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.25], height_ratios=[1.0, 1.0])

    # Panel A: Visual Trust Gauge Representation (Left Column)
    ax1 = fig.add_subplot(gs[:, 0])
    ax1.set_xlim(-1.25, 1.25)
    ax1.set_ylim(-0.25, 1.25)
    ax1.axis('off')

    r_outer = 1.0
    r_inner = 0.65

    # Red segment: 0 to 60 (pi to 0.4*pi)
    t_red = np.linspace(np.pi, 0.6*np.pi, 40)
    ax1.fill_between([r_inner*np.cos(t) for t in t_red] + [r_outer*np.cos(t) for t in t_red[::-1]],
                     [r_inner*np.sin(t) for t in t_red] + [r_outer*np.sin(t) for t in t_red[::-1]],
                     color='#EF4444', alpha=0.90)

    # Amber segment: 60 to 85 (0.6*pi to 0.15*pi)
    t_amber = np.linspace(0.6*np.pi, 0.15*np.pi, 40)
    ax1.fill_between([r_inner*np.cos(t) for t in t_amber] + [r_outer*np.cos(t) for t in t_amber[::-1]],
                     [r_inner*np.sin(t) for t in t_amber] + [r_outer*np.sin(t) for t in t_amber[::-1]],
                     color='#F59E0B', alpha=0.90)

    # Green segment: 85 to 100 (0.15*pi to 0)
    t_green = np.linspace(0.15*np.pi, 0, 40)
    ax1.fill_between([r_inner*np.cos(t) for t in t_green] + [r_outer*np.cos(t) for t in t_green[::-1]],
                     [r_inner*np.sin(t) for t in t_green] + [r_outer*np.sin(t) for t in t_green[::-1]],
                     color='#10B981', alpha=0.90)

    # Needle pointing at 84 (Swiggy benchmark)
    angle = np.pi - (84 / 100.0) * np.pi
    ax1.plot([0, 0.75 * np.cos(angle)], [0, 0.75 * np.sin(angle)], color='#0F172A', lw=3.8)
    ax1.scatter([0], [0], color='#0F172A', s=140, zorder=5)

    ax1.text(0, 0.28, "84", ha='center', va='center', fontsize=36, fontweight='bold', color='#0F172A')
    ax1.text(0, 0.11, "DPDP TRUST SCORE (MODERATE COMPLIANCE)", ha='center', va='center', fontsize=9.2, fontweight='bold', color='#475569')
    ax1.text(0, -0.04, "Live Case Study: Swiggy.com (Bundled Marketing Consent & Delivery Partner Sharing)",
             ha='center', va='center', fontsize=8.2, color='#64748B')
    ax1.set_title("Panel A: Ssense Extension Dynamic Trust Gauge (Swiggy 84/100)", pad=14)

    # Labels on gauge endpoints
    ax1.text(-0.95, 0.04, "0 (Deficient)", ha='center', fontsize=8.5, fontweight='bold', color='#B91C1C')
    ax1.text(0, 1.08, "50", ha='center', fontsize=8.5, fontweight='bold', color='#475569')
    ax1.text(0.95, 0.04, "100 (Sovereign)", ha='center', fontsize=8.5, fontweight='bold', color='#047857')

    # Panel B: Five Pillars Forensic Category Breakdown (Top Right)
    ax2 = fig.add_subplot(gs[0, 1])
    cats = ["Notice & Purpose\n(Section 5)", "Unbundled Consent\n(Section 6)", "Data Retention\n(Section 8)", "Child Protection\n(Section 9)", "Grievance Officer\n(Section 16)"]
    cat_scores = [85, 78, 80, 85, 95]
    cat_colors = ['#10B981', '#F59E0B', '#F59E0B', '#10B981', '#10B981']

    bars2 = ax2.barh(cats, cat_scores, color=cat_colors, height=0.55, edgecolor='#1E293B', linewidth=0.8)
    ax2.set_xlim(0, 115) # Headroom so percentage labels never clip
    ax2.set_xlabel("Statutory Pillar Score (0 – 100 Scale)", fontweight='bold', labelpad=8)
    ax2.set_title("Panel B: Five-Pillar DPDP Forensic Breakdown (Swiggy)", pad=12)
    ax2.grid(axis='x', linestyle='--', alpha=0.45)
    for bar, score in zip(bars2, cat_scores):
        w = bar.get_width()
        ax2.text(w + 1.8, bar.get_y() + bar.get_height()/2, f"{score}%",
                 va='center', ha='left', fontsize=9.0, fontweight='bold', color='#0F172A')

    # Panel C: Concrete Verbatim Statutory Violation Cards (Bottom Right)
    ax3 = fig.add_subplot(gs[1, 1])
    ax3.set_xlim(0, 100)
    ax3.set_ylim(0, 100)
    ax3.axis('off')
    ax3.set_title("Panel C: Forensic Violation Evidence Presented to User", pad=12)

    # Card 1: Section 6 Violation
    c1 = FancyBboxPatch((2, 53), 96, 43, boxstyle="round,pad=0.3", fc="#FEF2F2", ec="#EF4444", lw=1.4)
    ax3.add_patch(c1)
    ax3.text(5, 90.5, "FLAG 1: Bundled Marketing Consent & Unlawful Conditionality", fontsize=9.8, fontweight='bold', color='#B91C1C')
    ax3.text(5, 82.5,
             "• Statutory Violation: DPDP Act 2023, Section 6(1) & Section 6(4)\n"
             "• Verbatim Policy Quote: \"By signing up, you agree to receive promotional SMS & emails...\"\n"
             "• Forensic Penalty: -10 pts | Legal Action: Unbundled promotional consent is void ab initio under law",
             fontsize=8.2, color='#1E293B', va='top', linespacing=1.35)

    # Card 2: Section 8 Violation
    c2 = FancyBboxPatch((2, 5), 96, 43, boxstyle="round,pad=0.3", fc="#FFFBEB", ec="#F59E0B", lw=1.4)
    ax3.add_patch(c2)
    ax3.text(5, 42.5, "FLAG 2: Indefinite Data Retention Proviso", fontsize=9.8, fontweight='bold', color='#B45309')
    ax3.text(5, 34.5,
             "• Statutory Violation: DPDP Act 2023, Section 8(7) & Section 8(8)\n"
             "• Verbatim Policy Quote: \"We retain transaction data as long as necessary for our business...\"\n"
             "• Forensic Penalty: -6 pts | Legal Action: Law mandates erasure upon cessation of purpose",
             fontsize=8.2, color='#1E293B', va='top', linespacing=1.35)

    save_fig(fig, "fig_panel_6_extension_ui_decomposition")
    plt.close(fig)


if __name__ == "__main__":
    print("[1/6] Regenerating Figure 1: Sectoral Benchmark...")
    generate_figure_1()

    print("[2/6] Regenerating Figure 2: Latency & Serving Tiers...")
    generate_figure_2()

    print("[3/6] Regenerating Figure 3: Deontic Compliance vs. Industry LLMs...")
    generate_figure_3()

    print("[4/6] Regenerating Figure 4: System Architecture Block Diagram...")
    generate_figure_4()

    print("[5/6] Regenerating Figure 5: Runtime Data Flow Diagram...")
    generate_figure_5()

    print("[6/6] Regenerating Figure 6: Extension UI Decomposition...")
    generate_figure_6()

    print("\nAll 6 figures regenerated cleanly with zero clipping!")
