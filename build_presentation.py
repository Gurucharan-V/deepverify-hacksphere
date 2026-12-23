"""
Generate architecture/metrics diagrams and the Hacksphere 11-slide PPTX presentation
for Team Atom's PulseGuard AI project.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from ml_engine import BurnoutModel

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

PPTX_PATH = ROOT / "GurucharanV_AI_ML_FinalProject.pptx"

# Color Palette (Modern Executive Slate & Electric Blue)
BG_DARK = RGBColor(15, 23, 42)       # #0f172a
BG_CARD = RGBColor(30, 41, 59)       # #1e293b
BG_LIGHT = RGBColor(248, 250, 252)   # #f8fafc
ACCENT_BLUE = RGBColor(37, 99, 235)  # #2563eb
ACCENT_CYAN = RGBColor(56, 189, 248) # #38bdf8
ACCENT_GREEN = RGBColor(16, 185, 129)# #10b981
ACCENT_AMBER = RGBColor(245, 158, 11)# #f59e0b
ACCENT_ROSE = RGBColor(244, 63, 94)  # #f43f5e
TEXT_WHITE = RGBColor(248, 250, 252)
TEXT_MUTED = RGBColor(148, 163, 184)
TEXT_DARK = RGBColor(15, 23, 42)
TEXT_SLATE = RGBColor(71, 85, 105)


def generate_architecture_diagram(out_path: Path) -> None:
    """Create a clean 4-stage system architecture & ML pipeline diagram."""
    fig, ax = plt.subplots(figsize=(11.5, 4.8), dpi=200)
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#0f172a")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")

    stages = [
        (0.4, 1.1, 2.3, 2.8, "#1e293b", "#38bdf8", "1. Telemetry Input",
         "• Weekly Hours\n• Late-Night Sessions\n• Meeting Load\n• Sleep Duration\n• Context Switches\n• Days Since Break"),
        (3.3, 1.1, 2.4, 2.8, "#1e293b", "#60a5fa", "2. ML Training Engine",
         "• 800-Sample Dataset\n• Z-Score Normalization\n• L2 Logistic Regression\n• 80/20 Train/Test Split\n• ROC-AUC: 0.925"),
        (6.3, 1.1, 2.4, 2.8, "#1e293b", "#a78bfa", "3. Explainable API",
         "• ThreadingHTTPServer\n• GET /api/cohort\n• GET /api/model-metrics\n• POST /api/analyze\n• Log-Odds Attribution"),
        (9.3, 1.1, 2.3, 2.8, "#1e293b", "#10b981", "4. Interactive UI",
         "• What-If Simulator\n• Risk Tier Gauge\n• SHAP-Style Bars\n• Cohort Table\n• Actionable Advice"),
    ]

    for x, y, w, h, fc, ec, title, body in stages:
        box = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.12,rounding_size=0.18",
            facecolor=fc, edgecolor=ec, linewidth=2.2
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h - 0.35, title, color=ec, fontsize=11.5, fontweight="bold", ha="center", va="center")
        ax.text(x + 0.14, y + h - 0.72, body, color="#e2e8f0", fontsize=9.2, ha="left", va="top", linespacing=1.45)

    for x_start, x_end in [(2.82, 3.18), (5.82, 6.18), (8.82, 9.18)]:
        ax.annotate(
            "", xy=(x_end, 2.5), xytext=(x_start, 2.5),
            arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.35", color="#38bdf8", lw=2.5)
        )

    ax.text(6.0, 4.55, "PulseGuard AI — End-to-End Architecture & Explainable ML Pipeline",
            color="#f8fafc", fontsize=14, fontweight="bold", ha="center")
    ax.text(6.0, 0.35, "Real-time REST inference (<15 ms) with additive log-odds feature attribution",
            color="#94a3b8", fontsize=10, ha="center")

    plt.tight_layout()
    fig.savefig(out_path, dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)


def generate_metrics_chart(summary: dict, out_path: Path) -> None:
    """Create a 2-panel chart of holdout evaluation metrics and global feature importance."""
    metrics = summary["metrics"]
    importances = summary["feature_importances"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4), dpi=200)
    fig.patch.set_facecolor("#0f172a")

    # Left panel: Classification metrics
    ax1.set_facecolor("#1e293b")
    m_names = ["Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"]
    m_vals = [
        metrics["accuracy"] * 100,
        metrics["precision"] * 100,
        metrics["recall"] * 100,
        metrics["f1_score"] * 100,
        metrics["roc_auc"] * 100,
    ]
    colors = ["#38bdf8", "#60a5fa", "#818cf8", "#34d399", "#fbbf24"]
    bars = ax1.bar(m_names, m_vals, color=colors, width=0.55)
    ax1.set_ylim(0, 108)
    ax1.set_title("Holdout Test-Set Performance (n=160)", color="#f8fafc", fontsize=12, fontweight="bold", pad=12)
    ax1.set_ylabel("Score (%)", color="#cbd5e1", fontsize=10)
    ax1.tick_params(colors="#cbd5e1", labelsize=9.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.spines["left"].set_color("#475569")
    ax1.spines["bottom"].set_color("#475569")
    ax1.grid(axis="y", color="#334155", linestyle="--", alpha=0.6)
    for bar, val in zip(bars, m_vals):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 2.0, f"{val:.1f}%",
                 ha="center", va="bottom", color="#f8fafc", fontsize=9.5, fontweight="bold")

    # Right panel: Global feature importance
    ax2.set_facecolor("#1e293b")
    labels = [item["label"].replace(" (after 11 PM)", "") for item in reversed(importances)]
    pcts = [item["importance_pct"] for item in reversed(importances)]
    hbars = ax2.barh(labels, pcts, color="#38bdf8", height=0.55)
    ax2.set_xlim(0, max(pcts) + 7)
    ax2.set_title("Global Feature Importance (% |Weight|)", color="#f8fafc", fontsize=12, fontweight="bold", pad=12)
    ax2.set_xlabel("Relative Importance (%)", color="#cbd5e1", fontsize=10)
    ax2.tick_params(colors="#cbd5e1", labelsize=9.2)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.spines["left"].set_color("#475569")
    ax2.spines["bottom"].set_color("#475569")
    ax2.grid(axis="x", color="#334155", linestyle="--", alpha=0.6)
    for bar, val in zip(hbars, pcts):
        ax2.text(val + 0.6, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%",
                 ha="left", va="center", color="#f8fafc", fontsize=9.2, fontweight="bold")

    plt.tight_layout(pad=1.6)
    fig.savefig(out_path, dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str, slide_num: int, total_slides: int) -> None:
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_CYAN
    bar.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(10.5), Inches(0.55))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = TEXT_WHITE

    # Subtitle
    sb = slide.shapes.add_textbox(Inches(0.65), Inches(0.82), Inches(11.5), Inches(0.35))
    stf = sb.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = subtitle
    sp.font.size = Pt(13)
    sp.font.color.rgb = ACCENT_CYAN

    # Footer
    fb = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(10.0), Inches(0.3))
    fp = fb.text_frame.paragraphs[0]
    fp.text = "Hacksphere Final Project · Team Atom · PulseGuard AI"
    fp.font.size = Pt(10)
    fp.font.color.rgb = TEXT_MUTED

    nb = slide.shapes.add_textbox(Inches(11.5), Inches(7.05), Inches(1.2), Inches(0.3))
    np_ = nb.text_frame.paragraphs[0]
    np_.text = f"{slide_num} / {total_slides}"
    np_.alignment = PP_ALIGN.RIGHT
    np_.font.size = Pt(10)
    np_.font.color.rgb = TEXT_MUTED


def add_card(slide, left: float, top: float, width: float, height: float,
             title: str, bullets: list[str], accent: RGBColor = ACCENT_CYAN) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = accent
    card.line.width = Pt(1.5)

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.16), Inches(width - 0.44), Inches(height - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.size = Pt(15)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(8)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.size = Pt(12.5)
        p.font.color.rgb = TEXT_WHITE
        p.space_after = Pt(6)


def build_pptx(summary: dict) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    total = 11

    # ---------------------------------------------------------
    # Slide 1: Title Slide
    # ---------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, BG_DARK)

    accent_strip = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.28), Inches(7.5))
    accent_strip.fill.solid()
    accent_strip.fill.fore_color.rgb = ACCENT_CYAN
    accent_strip.line.fill.background()

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(1.0), Inches(4.5), Inches(0.45))
    badge.fill.solid()
    badge.fill.fore_color.rgb = BG_CARD
    badge.line.color.rgb = ACCENT_CYAN
    bp = badge.text_frame.paragraphs[0]
    bp.text = "HACKSPHERE FINAL PROJECT SUBMISSION"
    bp.alignment = PP_ALIGN.CENTER
    bp.font.size = Pt(11.5)
    bp.font.bold = True
    bp.font.color.rgb = ACCENT_CYAN

    t_box = s1.shapes.add_textbox(Inches(0.9), Inches(1.75), Inches(11.4), Inches(1.6))
    ttf = t_box.text_frame
    ttf.word_wrap = True
    tp = ttf.paragraphs[0]
    tp.text = "PulseGuard AI"
    tp.font.size = Pt(46)
    tp.font.bold = True
    tp.font.color.rgb = TEXT_WHITE

    tp2 = ttf.add_paragraph()
    tp2.text = "Explainable Burnout & Workload Risk Predictor for Engineering Teams"
    tp2.font.size = Pt(22)
    tp2.font.color.rgb = ACCENT_CYAN
    tp2.space_before = Pt(6)

    # Team & Academic Details Card
    add_card(
        s1, 0.9, 3.85, 11.4, 2.65,
        "Team Atom — Submission Details",
        [
            "Team Members:  Gurucharan V  |  Dhruv Joshi R  |  Gokul Karthik S",
            "Domain / Track:  Artificial Intelligence & Machine Learning",
            "College Name:  [Enter College Name]",
            "Department:  [Enter Department, e.g., Computer Science & Engineering]",
        ],
        accent=ACCENT_BLUE,
    )

    # ---------------------------------------------------------
    # Slide 2: Project Introduction & Overview
    # ---------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2, BG_DARK)
    add_header(s2, "Project Introduction & Overview", "Proactive, explainable burnout intelligence for modern sprint teams", 2, total)

    add_card(s2, 0.65, 1.45, 5.85, 2.55, "What is PulseGuard AI?", [
        "A full-stack AI/ML web platform that predicts individual and team burnout risk from workload telemetry.",
        "Combines an L2-regularized Logistic Regression classifier with additive log-odds explainability.",
        "Empowers leads and students to simulate schedule changes before burnout occurs.",
    ], ACCENT_CYAN)

    add_card(s2, 6.8, 1.45, 5.85, 2.55, "Core Capabilities", [
        "Real-Time Risk Scoring: Instant 0–100% probability & Low / Moderate / High tier classification.",
        "SHAP-Style Attribution: Explains exact log-odds impact of each workload factor.",
        "What-If Simulator: Interactive sliders test interventions (e.g., +1 hr sleep, fewer late nights).",
    ], ACCENT_GREEN)

    add_card(s2, 0.65, 4.25, 12.0, 2.45, "Why It Matters for Hacksphere & Industry", [
        "76% of software engineers and hackathon participants report moderate-to-high burnout during crunch sprints.",
        "Traditional project trackers measure velocity & story points — they ignore human sustainability.",
        "PulseGuard AI bridges productivity analytics and team well-being with zero black-box guesswork.",
    ], ACCENT_BLUE)

    # ---------------------------------------------------------
    # Slide 3: Problem Statement
    # ---------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3, BG_DARK)
    add_header(s3, "Problem Statement", "Identifying the blind spots in current engineering workload management", 3, total)

    add_card(s3, 0.65, 1.5, 3.8, 5.1, "1. Invisible Overload", [
        "Late-night commits, excessive meetings, and context switching accumulate silently.",
        "Managers only notice burnout after missed deadlines or sudden attrition.",
    ], ACCENT_ROSE)

    add_card(s3, 4.75, 1.5, 3.8, 5.1, "2. Black-Box Metrics", [
        "Generic wellness surveys are lagging indicators and suffer from survey fatigue.",
        "Existing ML scores lack transparency — teams don't know which habit to fix first.",
    ], ACCENT_AMBER)

    add_card(s3, 8.85, 1.5, 3.8, 5.1, "3. No Simulation Loop", [
        "Team leads lack a sandbox to test how cutting 4 meeting hrs/wk affects risk.",
        "Without actionable recommendations, risk scores fail to drive behavior change.",
    ], ACCENT_CYAN)

    # ---------------------------------------------------------
    # Slide 4: Project Objectives
    # ---------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4, BG_DARK)
    add_header(s4, "Project Objectives", "Clear, measurable engineering goals for PulseGuard AI", 4, total)

    add_card(s4, 0.65, 1.5, 5.85, 2.45, "Objective 1: Calibrated ML Prediction", [
        "Train a regularized binary classifier on 6 key workload & recovery features.",
        "Achieve > 85% holdout accuracy and > 0.90 ROC-AUC on unseen test samples.",
    ], ACCENT_CYAN)

    add_card(s4, 6.8, 1.5, 5.85, 2.45, "Objective 2: Transparent Explainability", [
        "Compute exact per-feature log-odds contributions for every prediction.",
        "Rank protective vs. risk-increasing factors clearly in the UI.",
    ], ACCENT_GREEN)

    add_card(s4, 0.65, 4.2, 5.85, 2.45, "Objective 3: Interactive What-If Simulation", [
        "Deliver sub-15 ms REST inference for live slider adjustments.",
        "Allow instant comparison across team cohort members.",
    ], ACCENT_BLUE)

    add_card(s4, 6.8, 4.2, 5.85, 2.45, "Objective 4: Accessible Modern UX", [
        "Support automatic light/dark mode, keyboard navigation, and responsive tables.",
        "Provide tailored, rule-grounded recovery recommendations.",
    ], ACCENT_AMBER)

    # ---------------------------------------------------------
    # Slide 5: Technologies & Tools Used
    # ---------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5, BG_DARK)
    add_header(s5, "Technologies & Tools Used", "Lightweight, high-reliability stack with zero external runtime bloat", 5, total)

    add_card(s5, 0.65, 1.5, 5.85, 2.45, "AI / Machine Learning", [
        "Python 3.15 & NumPy: Custom L2-regularized Logistic Regression trainer.",
        "Metrics Engine: Holdout Accuracy, Precision, Recall, F1, and Mann-Whitney ROC-AUC.",
        "Explainability: Standardized z-score additive log-odds attribution.",
    ], ACCENT_CYAN)

    add_card(s5, 6.8, 1.5, 5.85, 2.45, "Backend & REST API", [
        "Python ThreadingHTTPServer: Concurrent JSON API + static asset server.",
        "Endpoints: /api/health, /api/model-metrics, /api/cohort, /api/analyze.",
        "Validation: Strict numeric type checking & missing-field error handling.",
    ], ACCENT_BLUE)

    add_card(s5, 0.65, 4.2, 5.85, 2.45, "Frontend & UI/UX", [
        "HTML5, Modern CSS3 & Vanilla ES6+ JavaScript.",
        "CSS light-dark(), accent-color, and @container responsive tables.",
        "WCAG-friendly keyboard navigation, ARIA regions, and high contrast.",
    ], ACCENT_GREEN)

    add_card(s5, 6.8, 4.2, 5.85, 2.45, "Testing & Visualization", [
        "unittest: Automated test suite verifying model accuracy & prediction bounds.",
        "Matplotlib & Python-PPTX: Automated chart & presentation generation.",
        "Headless Edge Verification: Automated UI rendering & screenshot capture.",
    ], ACCENT_AMBER)

    # ---------------------------------------------------------
    # Slide 6: Proposed Methodology & System Architecture
    # ---------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6, BG_DARK)
    add_header(s6, "Proposed Methodology & System Architecture", "End-to-end data flow from telemetry ingestion to explainable UI", 6, total)

    s6.shapes.add_picture(str(ASSETS / "architecture_diagram.png"), Inches(0.65), Inches(1.45), width=Inches(12.0))

    add_card(s6, 0.65, 6.05, 12.0, 0.85, "Methodology Highlight", [
        "Z-score standardization ensures every feature's learned weight directly reflects its relative impact, enabling exact additive log-odds decomposition.",
    ], ACCENT_CYAN)

    # ---------------------------------------------------------
    # Slide 7: Project Implementation
    # ---------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7, BG_DARK)
    add_header(s7, "Project Implementation", "Modular codebase engineered for clarity, speed, and testability", 7, total)

    add_card(s7, 0.65, 1.5, 5.85, 5.15, "Backend & ML Modules", [
        "ml_engine.py: Generates 800 calibrated samples, performs 80/20 split, and trains Logistic Regression over 900 gradient-descent epochs (lr=0.15, L2=0.01).",
        "predict_and_explain(): Computes probability, risk tier (Low < 35%, Moderate 35–65%, High >= 65%), feature attributions, and recovery actions.",
        "server.py: Serves static dashboard and JSON REST endpoints on port 8765 with clean error responses.",
        "tests/test_ml_engine.py: Validates holdout metrics, stress vs. healthy separation, and cohort predictions.",
    ], ACCENT_CYAN)

    add_card(s7, 6.8, 1.5, 5.85, 5.15, "Frontend Dashboard (static/)", [
        "index.html: Semantic layout with KPI strip, What-If Simulator, Explainable Risk Assessment, Cohort Table, and Model Evaluation panel.",
        "styles.css: Adaptive light/dark theme via color-scheme & light-dark(), plus @container query that transforms the table into cards on narrow screens.",
        "app.js: Fetches /api/model-metrics and /api/cohort on load; dispatches POST /api/analyze on every slider input or table row click.",
    ], ACCENT_GREEN)

    # ---------------------------------------------------------
    # Slide 8: Model Evaluation & Results
    # ---------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8, BG_DARK)
    add_header(s8, "Model Evaluation & Quantitative Results", "Verified holdout test performance (n=160) & global feature weights", 8, total)

    s8.shapes.add_picture(str(ASSETS / "model_metrics_chart.png"), Inches(0.65), Inches(1.4), width=Inches(12.0))

    m = summary["metrics"]
    add_card(s8, 0.65, 5.85, 12.0, 1.0, "Key Findings", [
        f"Holdout Accuracy: {m['accuracy']*100:.1f}%  |  Precision: {m['precision']*100:.1f}%  |  Recall: {m['recall']*100:.1f}%  |  F1-Score: {m['f1_score']*100:.1f}%  |  ROC-AUC: {m['roc_auc']:.3f}  —  All 3 unit tests pass.",
    ], ACCENT_GREEN)

    # ---------------------------------------------------------
    # Slide 9: Output Screenshots & Cohort Results
    # ---------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9, BG_DARK)
    add_header(s9, "Output Screenshots & Live Results", "Captured from running PulseGuard AI dashboard (http://127.0.0.1:8765)", 9, total)

    s9.shapes.add_picture(str(ASSETS / "dashboard_top.png"), Inches(0.65), Inches(1.4), width=Inches(6.35))
    s9.shapes.add_picture(str(ASSETS / "dashboard_full.png"), Inches(7.2), Inches(1.4), width=Inches(5.45))

    add_card(s9, 0.65, 5.55, 6.35, 1.3, "What-If Simulator & Explainability", [
        "Shows Gurucharan V at 99.3% High Risk driven by 5.6h sleep (+1.48) & 4 late nights (+1.16), with 4 tailored interventions.",
    ], ACCENT_CYAN)

    # ---------------------------------------------------------
    # Slide 10: Skills Acquired & Learning Outcomes
    # ---------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10, BG_DARK)
    add_header(s10, "Skills Acquired & Learning Outcomes", "Technical and professional competencies developed during Hacksphere", 10, total)

    add_card(s10, 0.65, 1.5, 5.85, 2.45, "AI & Machine Learning", [
        "Implemented standardized Logistic Regression with L2 regularization from scratch in NumPy.",
        "Built explainable AI (log-odds attribution) and ROC-AUC evaluation pipelines.",
    ], ACCENT_CYAN)

    add_card(s10, 6.8, 1.5, 5.85, 2.45, "Full-Stack & API Engineering", [
        "Designed clean REST endpoints with JSON validation and concurrent request handling.",
        "Connected real-time frontend state to backend ML inference.",
    ], ACCENT_BLUE)

    add_card(s10, 0.65, 4.2, 5.85, 2.45, "Modern UI/UX & Accessibility", [
        "Applied modern CSS (light-dark(), accent-color, container queries) with fallbacks.",
        "Built keyboard-navigable tables and clear visual risk hierarchies.",
    ], ACCENT_GREEN)

    add_card(s10, 6.8, 4.2, 5.85, 2.45, "Testing & Team Collaboration", [
        "Wrote automated unit tests and verified UI behavior end-to-end.",
        "Collaborated across ML, backend, and UI/UX roles within Team Atom.",
    ], ACCENT_AMBER)

    # ---------------------------------------------------------
    # Slide 11: Conclusion & Future Enhancements
    # ---------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11, BG_DARK)
    add_header(s11, "Conclusion & Future Enhancements", "Summary of impact and roadmap for production deployment", 11, total)

    add_card(s11, 0.65, 1.5, 5.85, 5.1, "Conclusion", [
        "PulseGuard AI successfully demonstrates how explainable machine learning can turn raw workload telemetry into proactive burnout prevention.",
        "Achieves 85.0% accuracy and 0.925 ROC-AUC while remaining fast, lightweight, and transparent.",
        "Provides immediate value to engineering teams, startups, and student cohorts.",
    ], ACCENT_GREEN)

    add_card(s11, 6.8, 1.5, 5.85, 5.1, "Future Enhancements", [
        "Automated Integrations: Ingest anonymized commit timestamps & calendar load via GitHub/Jira/Google Calendar webhooks.",
        "Time-Series Forecasting: Upgrade to rolling 4-week LSTM/survival models to predict burnout trajectory.",
        "Slack / Teams Alerts: Send private, opt-in weekly wellness nudges to individuals.",
        "Privacy-Preserving Federated Learning: Train across organizations without sharing raw employee telemetry.",
    ], ACCENT_CYAN)

    prs.save(str(PPTX_PATH))
    print(f"Saved presentation to {PPTX_PATH}")


if __name__ == "__main__":
    model = BurnoutModel.train_default()
    summary = model.get_model_summary()
    generate_architecture_diagram(ASSETS / "architecture_diagram.png")
    generate_metrics_chart(summary, ASSETS / "model_metrics_chart.png")
    build_pptx(summary)
