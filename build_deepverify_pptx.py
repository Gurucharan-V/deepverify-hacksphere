"""
Generate the Light-Theme DeepVerify System Architecture diagram and the 11-slide
Hacksphere PPTX: GurucharanV_Cybersecurity_DeepVerify.pptx
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
PPTX_PATH = ROOT / "GurucharanV_Cybersecurity_DeepVerify_Light.pptx"

# Clean Executive Light Theme Palette
BG_LIGHT = RGBColor(248, 250, 252)      # #F8FAFC
BG_WHITE = RGBColor(255, 255, 255)      # #FFFFFF
BG_TINT = RGBColor(239, 246, 255)       # #EFF6FF
BORDER_SLATE = RGBColor(203, 213, 225)  # #CBD5E1

NAVY = RGBColor(30, 58, 138)            # #1E3A8A
BLUE = RGBColor(37, 99, 235)            # #2563EB
TEAL = RGBColor(13, 148, 136)           # #0D9488
GREEN = RGBColor(5, 150, 105)           # #059669
AMBER = RGBColor(217, 119, 6)           # #D97706
ROSE = RGBColor(225, 29, 72)            # #E11D48

TEXT_DARK = RGBColor(15, 23, 42)        # #0F172A
TEXT_BODY = RGBColor(51, 65, 85)        # #334155
TEXT_MUTED = RGBColor(100, 116, 139)    # #64748B
TEXT_WHITE = RGBColor(255, 255, 255)


def generate_light_architecture(out_path: Path) -> None:
    """Create a crisp light-theme system architecture diagram for DeepVerify."""
    fig, ax = plt.subplots(figsize=(11.8, 4.7), dpi=200)
    fig.patch.set_facecolor("#F8FAFC")
    ax.set_facecolor("#F8FAFC")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")

    boxes = [
        (0.35, 1.05, 2.4, 2.85, "#FFFFFF", "#2563EB", "1. In-Call Mobile Overlay",
         "• Floats Over Live Phone Call\n• Elder Mode + Voice Prompts\n• Basic-Phone Missed-Call IVR\n• Red-Flag Tap Checklist\n• 1-Tap Panic Button"),
        (3.3, 1.05, 2.55, 2.85, "#FFFFFF", "#059669", "2. On-Device 2-Way TOTP",
         "• Offline HMAC-SHA256\n• Elder Speaks Random Word\n• Caller App Computes Reply\n• 30s Expiry (No Replay)\n• Works With Zero Internet"),
        (6.4, 1.05, 2.45, 2.85, "#FFFFFF", "#7C3AED", "3. Family Ping & UPI Guard",
         "• 'Where is Arjun?' Mid-Call\n• Live Safety Status Clues\n• UPI New/Scam ID Warning\n• Surprise Consent Drills\n• Adaptive Training"),
        (9.4, 1.05, 2.25, 2.85, "#FFFFFF", "#E11D48", "4. Trusted Circle Alert",
         "• Missed-Call -> Alerts All\n• Instant Guardian Call + SMS\n• Lock UPI / Transfers\n• Audit Trail Logging\n• Zero AI Audio Fragility"),
    ]

    for x, y, w, h, fc, ec, title, body in boxes:
        rect = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.12,rounding_size=0.18",
            facecolor=fc, edgecolor=ec, linewidth=2.2,
        )
        ax.add_patch(rect)
        # Header band inside card
        band = patches.FancyBboxPatch(
            (x, y + h - 0.56), w, 0.56,
            boxstyle="round,pad=0.08,rounding_size=0.14",
            facecolor=ec, edgecolor=ec, linewidth=0,
        )
        ax.add_patch(band)
        ax.text(x + w / 2, y + h - 0.28, title, color="#FFFFFF", fontsize=10.8, fontweight="bold", ha="center", va="center")
        ax.text(x + 0.14, y + h - 0.78, body, color="#1E293B", fontsize=9.0, ha="left", va="top", linespacing=1.48)

    for x0, x1 in [(2.88, 3.18), (5.98, 6.28), (8.98, 9.28)]:
        ax.annotate(
            "", xy=(x1, 2.45), xytext=(x0, 2.45),
            arrowprops=dict(arrowstyle="->,head_width=0.35,head_length=0.35", color="#2563EB", lw=2.5),
        )

    ax.text(6.0, 4.55, "DeepVerify — Offline TOTP Rotating Challenge & Trusted Circle Architecture",
            color="#0F172A", fontsize=13.5, fontweight="bold", ha="center")
    ax.text(6.0, 0.32, "Works 100% offline for challenge verification · Real-time Trusted Circle escalation on mismatch or Panic Tap",
            color="#475569", fontsize=9.8, ha="center")

    plt.tight_layout()
    fig.savefig(out_path, dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)


def set_bg(slide, color: RGBColor = BG_LIGHT) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str, num: int, total: int) -> None:
    # Top navy bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.24), Inches(11.8), Inches(0.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = TEXT_DARK

    # Subtitle
    sb = slide.shapes.add_textbox(Inches(0.65), Inches(0.75), Inches(11.8), Inches(0.35))
    stf = sb.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = subtitle
    sp.font.size = Pt(12.5)
    sp.font.bold = True
    sp.font.color.rgb = BLUE

    # Divider line
    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.16), Inches(12.03), Inches(0.02))
    div.fill.solid()
    div.fill.fore_color.rgb = BORDER_SLATE
    div.line.fill.background()

    # Footer
    fb = slide.shapes.add_textbox(Inches(0.65), Inches(7.08), Inches(10.0), Inches(0.28))
    fp = fb.text_frame.paragraphs[0]
    fp.text = "Hacksphere · DeepVerify (Team Atom) · Easwari Engineering College"
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = TEXT_MUTED

    nb = slide.shapes.add_textbox(Inches(11.5), Inches(7.08), Inches(1.18), Inches(0.28))
    np_ = nb.text_frame.paragraphs[0]
    np_.text = f"{num} / {total}"
    np_.alignment = PP_ALIGN.RIGHT
    np_.font.size = Pt(9.5)
    np_.font.bold = True
    np_.font.color.rgb = TEXT_MUTED


def add_card(slide, left: float, top: float, width: float, height: float,
             title: str, bullets: list[str], accent: RGBColor = BLUE) -> None:
    # White card with subtle slate border
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = BG_WHITE
    card.line.color.rgb = BORDER_SLATE
    card.line.width = Pt(1.25)

    # Colored left accent stripe
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.12), Inches(0.08), Inches(height - 0.24))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.26), Inches(top + 0.15), Inches(width - 0.42), Inches(height - 0.28))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.size = Pt(14.5)
    p0.font.bold = True
    p0.font.color.rgb = accent
    p0.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_BODY
        p.space_after = Pt(5)


def build_pptx() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    total = 11

    # Slide 1: Title Slide (Clean Light Theme with Navy Left Accent)
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)

    left_panel = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.45), Inches(7.5))
    left_panel.fill.solid()
    left_panel.fill.fore_color.rgb = NAVY
    left_panel.line.fill.background()

    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(0.9), Inches(5.3), Inches(0.44))
    badge.fill.solid()
    badge.fill.fore_color.rgb = BG_TINT
    badge.line.color.rgb = BLUE
    badge.line.width = Pt(1.25)
    bp = badge.text_frame.paragraphs[0]
    bp.text = "HACKSPHERE · CHENNAI INSTITUTE OF TECHNOLOGY"
    bp.alignment = PP_ALIGN.CENTER
    bp.font.size = Pt(11)
    bp.font.bold = True
    bp.font.color.rgb = NAVY

    tb = s1.shapes.add_textbox(Inches(0.95), Inches(1.55), Inches(11.4), Inches(1.7))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = "DeepVerify"
    p1.font.size = Pt(50)
    p1.font.bold = True
    p1.font.color.rgb = TEXT_DARK

    p2 = tf.add_paragraph()
    p2.text = "Offline Rotating-Challenge & Trusted Circle Defense Against AI Voice-Clone Scams"
    p2.font.size = Pt(20)
    p2.font.bold = True
    p2.font.color.rgb = BLUE
    p2.space_before = Pt(6)

    add_card(s1, 0.95, 3.65, 11.4, 2.95, "Submission & Team Details (Team Atom)", [
        "Student Name:  Gurucharan V   (Team Atom: Gurucharan V, Dhruv Joshi R, Gokul Karthik S)",
        "College:  Easwari Engineering College (SRM Easwari Engineering College)",
        "Department:  B.E. CSE (AI & ML)",
        "Domain / Track:  Cybersecurity",
    ], NAVY)

    # Slide 2: Project Introduction & Overview
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header(s2, "Project Introduction & Overview", "Human-centric cryptographic defense against AI voice-cloning & emergency scams", 2, total)

    add_card(s2, 0.65, 1.4, 5.85, 2.6, "What is DeepVerify?", [
        "An in-call mobile overlay & telecom bridge (not a website) that runs during a live call between two family members.",
        "Elder reads a random word; caller's app turns it into a 30s HMAC-SHA256 reply—stolen phrases cannot be reused.",
        "Includes Missed-Call Panic for basic phones, 'Where is Arjun?' mid-call ping, UPI Guard, and Surprise Drills.",
    ], BLUE)

    add_card(s2, 6.8, 1.4, 5.85, 2.6, "Core Innovations", [
        "Zero-Internet Verification: Challenge phrases rotate every 30s locally on family devices.",
        "Scam Rehearsal Trainer: Builds muscle memory against urgent hospital, UPI, and KYC scripts.",
        "Elder Mode + 1-Tap Panic: High-contrast UI, local-language prompts (EN/TA/HI), instant guardian alert.",
    ], GREEN)

    add_card(s2, 0.65, 4.25, 12.0, 2.45, "Why DeepVerify Wins Against Modern Deepfakes", [
        "AI voice clones now need only 3 seconds of public audio and bypass noisy phone codecs where AI detectors fail.",
        "Instead of trying to detect synthetic audio waves, DeepVerify proves caller identity through shared offline cryptography.",
        "Even if an attacker clones a voice perfectly, they cannot guess the 30-second rotating family phrase.",
    ], TEAL)

    # Slide 3: Problem Statement & Competitive Comparison
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header(s3, "Problem Statement & Solution Comparison", "Problem Solving Approach (20%): Why existing deepfake tools fail everyday families", 3, total)

    add_card(s3, 0.65, 1.38, 12.0, 1.8, "The Problem", [
        "Voice-cloning scams exploit artificial urgency ('hospital emergency', 'frozen bank KYC') to coerce instant UPI transfers.",
        "Elderly users and non-technical families have no reliable, offline way to verify if a distressed caller is truly their relative.",
    ], ROSE)

    tbl_shape = s3.shapes.add_table(4, 4, Inches(0.65), Inches(3.4), Inches(12.0), Inches(3.3))
    table = tbl_shape.table
    headers = ["Capability", "McAfee Deepfake Detector", "Pindrop", "DeepVerify (Ours)"]
    data = [
        ["Target Platform & Access", "PC-only (Select AI PCs)", "Enterprise Call Centers Only", "Mobile & Web (Any Family Device)"],
        ["Core Verification Method", "Cloud/NPU Audio AI Model", "Enterprise Voice Biometrics", "Offline TOTP Challenge + Rehearsal"],
        ["Elder UX & Panic Flow", "None (Technical Score)", "None (B2B Fraud Dashboard)", "Elder Mode + Local Prompts + 1-Tap Panic"],
    ]
    for i, w in enumerate([Inches(2.6), Inches(3.0), Inches(3.0), Inches(3.4)]):
        table.columns[i].width = w

    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY if c_idx < 3 else GREEN
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.bold = True
        p.font.size = Pt(12)
        p.font.color.rgb = TEXT_WHITE

    for r_idx, row in enumerate(data, start=1):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = BG_TINT if c_idx == 3 else BG_WHITE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(11.5)
            p.font.bold = (c_idx in (0, 3))
            p.font.color.rgb = GREEN if c_idx == 3 else TEXT_DARK

    # Slide 4: Project Objectives & Human-Process Shift
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header(s4, "Project Objectives & Human-Process Shift", "Innovation & Creativity (25%): Shifting from fragile AI detection to human-proof protocols", 4, total)

    add_card(s4, 0.65, 1.4, 5.85, 2.5, "1. Two-Way 30s Challenge & Family Drills", [
        "Elder reads a random word (e.g., MANGO); caller's app computes the 30s HMAC reply — stolen phrases cannot be reused.",
        "Surprise Family Drills (with consent) send safe fake scams and adapt difficulty to the elder's response.",
    ], BLUE)

    add_card(s4, 6.8, 1.4, 5.85, 2.5, "2. Missed-Call Panic & 'Where is Arjun?' Ping", [
        "Missed-Call Panic: Basic-phone elders give one missed call to alert all guardians simultaneously.",
        "One-Tap 'Where is Arjun?' Check: Pings the real family member mid-call to tap 'I'm safe' or 'It's me'.",
    ], GREEN)

    add_card(s4, 0.65, 4.18, 5.85, 2.5, "3. Family Status & Red-Flag Checklist", [
        "Family Safety Status ('Travelling', 'In an exam', 'At work') gives elders an instant clue, not sole proof.",
        "Red-Flag Checklist: Elder taps caller tactics ('Urgent', 'Don't tell anyone', 'New number') for clear next steps.",
    ], AMBER)

    add_card(s4, 6.8, 4.18, 5.85, 2.5, "4. UPI ID Warning & Elder-First Design", [
        "Before paying, UPI ID Warning flags if a UPI ID is new to the family or reported by other users.",
        "Elder Mode scales tap targets, contrast, and Tamil/Hindi/English guidance for zero-friction defense.",
    ], ROSE)

    # Slide 5: Technologies & Tools Used
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header(s5, "Technologies & Tools Used", "Lightweight, offline-capable security stack built for reliability", 5, total)

    add_card(s5, 0.65, 1.4, 5.85, 2.5, "Cryptography & Security Engine", [
        "Python 3.15 (hmac, hashlib, struct): RFC-aligned HMAC-SHA256 TOTP generator.",
        "Word-Bank Mapping: Converts truncated HMAC output into 2-word + 3-digit phrases.",
        "Clock-Drift Window: +/- 30s tolerance for seamless family verification.",
    ], BLUE)

    add_card(s5, 6.8, 1.4, 5.85, 2.5, "Backend & REST Services", [
        "ThreadingHTTPServer: Fast, zero-dependency local API server.",
        "Endpoints: /api/challenges, /api/verify, /api/rehearsal, /api/panic.",
        "Session Audit Log: Tracks panic escalations with timestamps.",
    ], TEAL)

    add_card(s5, 0.65, 4.18, 5.85, 2.5, "Frontend & Elder Mode UI", [
        "HTML5, Modern CSS3 (light-dark(), high-contrast tokens) & Vanilla JS.",
        "Responsive Trusted Circle cards + accessible ARIA live regions.",
        "Multilingual Prompt Switcher (English, Tamil, Hindi).",
    ], GREEN)

    add_card(s5, 6.8, 4.18, 5.85, 2.5, "Verification & Presentation", [
        "unittest: Automated cryptographic TOTP generation & mismatch tests.",
        "Headless Edge Capture: Real UI screenshots in Standard and Elder Mode.",
        "Matplotlib & Python-PPTX: System architecture & deck automation.",
    ], AMBER)

    # Slide 6: Proposed Methodology & System Architecture
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header(s6, "Proposed Methodology & System Architecture", "Technical Implementation (25%): Local TOTP engine + Trusted Circle Alert flow", 6, total)

    s6.shapes.add_picture(str(ASSETS / "deepverify_architecture_light.png"), Inches(0.65), Inches(1.38), width=Inches(12.0))

    add_card(s6, 0.65, 5.95, 12.0, 0.9, "Security Guarantee", [
        "Shared secrets never leave family devices during verification; only the 1-Tap Panic Alert requires network dispatch to notify guardians.",
    ], GREEN)

    # Slide 7: Project Implementation
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_header(s7, "Project Implementation", "End-to-end working prototype with automated unit tests", 7, total)

    add_card(s7, 0.65, 1.4, 5.85, 5.25, "Backend & Cryptographic Logic", [
        "deepverify_engine.py: Two-Way HMAC-SHA256 challenge bound to elder's random word, UPI ID risk checker, and Red-Flag scorer.",
        "api/index.py & deepverify_server.py: Serverless & local REST endpoints (/api/challenges, /api/verify, /api/ping-member, /api/check-upi, /api/red-flags, /api/drill, /api/missed-call-panic).",
        "tests/test_deepverify.py: Verifies replay prevention, UPI warning tiers, and red-flag scoring (all 6 tests passing).",
    ], BLUE)

    add_card(s7, 6.8, 1.4, 5.85, 5.25, "Frontend & Interactive Flows", [
        "public/ & deepverify_static/: Single-screen clarity with 1-Tap & Missed-Call Panic, Two-Way Challenge, 'Where is Arjun?' Ping, UPI Warning, and Red-Flag Checklist.",
        "Elder Mode (?elder=1): Enlarges typography, contrast, and Panic Button hit area with English/Tamil/Hindi prompts.",
        "Deployed live on Vercel (https://hacksphere-kappa.vercel.app) & GitHub (Gurucharan-V/deepverify-hacksphere).",
    ], GREEN)

    # Slide 8: User Experience & Design (Elder Mode + 1-Tap Panic Flow)
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_header(s8, "User Experience & Design: Elder Mode & Panic Flow", "User Experience & Design (20%): Zero-friction protection for senior citizens", 8, total)

    add_card(s8, 0.65, 1.4, 5.85, 2.5, "1. Elder Mode Accessibility", [
        "1-click toggle (or ?elder=1) enlarges challenge phrases, buttons, and contrast.",
        "Eliminates tiny menus and technical jargon ('HMAC', 'confidence %') from the primary view.",
    ], AMBER)

    add_card(s8, 6.8, 1.4, 5.85, 2.5, "2. Local-Language Voice Prompts", [
        "Instant switcher for English, தமிழ் (Tamil), and हिन्दी (Hindi) guidance.",
        "Tells elders clearly: 'Ask for the Rotating Challenge phrase; if they hesitate, tap Panic.'",
    ], BLUE)

    add_card(s8, 0.65, 4.18, 12.0, 2.55, "3. The 1-Tap Panic Button Flow", [
        "Step 1: Elder receives suspicious distressed call -> taps oversized red '1-TAP PANIC ALERT' button.",
        "Step 2: App immediately dispatches SMS + Push alert to Trusted Circle (Gurucharan V, Dhruv Joshi R, Gokul Karthik S).",
        "Step 3: App logs critical event and instructs user to lock UPI/bank transfers until a guardian calls back.",
    ], ROSE)

    # Slide 9: Output Screenshots & Live Results
    s9 = prs.slides.add_slide(blank)
    set_bg(s9)
    add_header(s9, "Output Screenshots & Mobile In-Call Simulator", "Presentation & Documentation (10%): Interactive mobile in-call overlay prototype", 9, total)

    s9.shapes.add_picture(str(ASSETS / "deepverify_main.png"), Inches(1.85), Inches(1.35), height=Inches(4.25))
    s9.shapes.add_picture(str(ASSETS / "deepverify_elder.png"), Inches(7.75), Inches(1.35), height=Inches(4.25))

    add_card(s9, 0.65, 5.75, 5.9, 1.15, "In-Call Overlay Mode (Left)", [
        "Floats over live call with Two-Way Challenge, 'Where is Arjun?' Ping, and Missed-Call Panic.",
    ], BLUE)

    add_card(s9, 6.78, 5.75, 5.9, 1.15, "Elder Mode: ON (Right)", [
        "Oversized 1-Tap Panic Button, Tamil/Hindi/EN voice prompts, and high-contrast codes.",
    ], ROSE)

    # Slide 10: Skills Acquired & Learning Outcomes
    s10 = prs.slides.add_slide(blank)
    set_bg(s10)
    add_header(s10, "Skills Acquired & Learning Outcomes", "Practical cybersecurity, engineering, and human-centered design outcomes", 10, total)

    add_card(s10, 0.65, 1.4, 5.85, 2.5, "Applied Cryptography & Security", [
        "Implemented RFC-style HMAC-SHA256 TOTP rotation and drift-tolerant verification.",
        "Designed threat models against AI voice-cloning and social engineering.",
    ], BLUE)

    add_card(s10, 6.8, 1.4, 5.85, 2.5, "Full-Stack Web & API Design", [
        "Built RESTful verification and panic-alert endpoints in Python.",
        "Connected real-time polling and ARIA-accessible feedback in vanilla JS.",
    ], TEAL)

    add_card(s10, 0.65, 4.18, 5.85, 2.5, "Inclusive UI/UX Design", [
        "Engineered Elder Mode with large tap targets and multilingual prompts.",
        "Validated visual hierarchy and contrast across standard and elder modes.",
    ], GREEN)

    add_card(s10, 6.8, 4.18, 5.85, 2.5, "Testing & Team Collaboration", [
        "Wrote automated unit tests for cryptographic verification edge cases.",
        "Coordinated cybersecurity, UX, and full-stack delivery across Team Atom.",
    ], AMBER)

    # Slide 11: Conclusion & Future Enhancements
    s11 = prs.slides.add_slide(blank)
    set_bg(s11)
    add_header(s11, "Conclusion & Future Enhancements", "Impact summary and roadmap for real-world mobile deployment", 11, total)

    add_card(s11, 0.65, 1.4, 5.85, 5.2, "Conclusion", [
        "DeepVerify proves that defeating AI voice-clone scams does not require fragile, cloud-only audio detectors.",
        "By combining offline 30s Rotating Challenge codes, Scam Rehearsal, and an Elder-first 1-Tap Panic flow, families gain immediate, verifiable protection.",
        "Ready for low-cost deployment across Android, iOS, and web browsers.",
    ], GREEN)

    add_card(s11, 6.8, 1.4, 5.85, 5.2, "Future Enhancements", [
        "Android Call-Overlay Integration: Auto-display the caller's Rotating Challenge phrase on incoming calls.",
        "NFC / QR Family Pairing: Instant offline secret exchange when family members meet in person.",
        "Web Speech API Voice Playback: Spoken Tamil, Hindi, and regional-language alerts for visually impaired elders.",
        "Bank & UPI Cooldown Hooks: Optional 15-minute transfer lock triggered automatically by the Panic Button.",
    ], BLUE)

    prs.save(str(PPTX_PATH))
    print(f"Saved Light-Theme PPTX to {PPTX_PATH}")


if __name__ == "__main__":
    generate_light_architecture(ASSETS / "deepverify_architecture_light.png")
    build_pptx()
