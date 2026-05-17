"""PDF report generator — creates downloadable risk assessment reports."""

from datetime import datetime


def generate_report_html(analysis: dict) -> str:
    """Generate a polished HTML report from analysis results."""
    summary = analysis.get("summary", {})
    clauses = analysis.get("clauses", [])
    risk_breakdown = analysis.get("risk_breakdown", {})

    clauses_html = "".join([_render_clause_html(c) for c in clauses])

    category_breakdown_html = ""
    cat_bd = risk_breakdown.get("category_breakdown", {})
    if cat_bd:
        rows = ""
        for cat, score in sorted(cat_bd.items(), key=lambda x: x[1], reverse=True):
            color = _score_color(score)
            label = cat.replace("_", " ").title()
            rows += f"""
            <tr>
                <td style="padding:8px 12px;font-weight:500">{label}</td>
                <td style="padding:8px 12px;width:60%">
                    <div style="background:#e2e8f0;border-radius:4px;height:8px;width:100%">
                        <div style="background:{color};border-radius:4px;height:100%;width:{score}%"></div>
                    </div>
                </td>
                <td style="padding:8px 12px;font-weight:700;color:{color}">{score}</td>
            </tr>
            """
        category_breakdown_html = f"""
        <div style="margin:24px 0">
            <h3 style="color:#4f46e5;margin-bottom:12px">Risk by Category</h3>
            <table style="width:100%;border-collapse:collapse">{rows}</table>
        </div>
        """

    risk_level = summary.get("overall_risk_level", "neutral")
    risk_color = {
        "critical": "#ef4444",
        "high": "#f59e0b",
        "medium": "#3b82f6",
        "low": "#22c55e",
        "neutral": "#6b7280",
    }.get(risk_level, "#6b7280")

    top_concerns_html = ""
    for concern in summary.get("top_3_concerns", []):
        top_concerns_html += f'<li style="margin:6px 0;color:#374151">{concern}</li>'

    recommendation = summary.get("signing_recommendation", "NEGOTIATE_FIRST")
    rec_colors = {
        "SIGN_AS_IS": "#22c55e",
        "NEGOTIATE_FIRST": "#f59e0b",
        "DO_NOT_SIGN": "#ef4444",
    }
    rec_color = rec_colors.get(recommendation, "#f59e0b")

    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=DM+Serif+Display&display=swap');
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'DM Sans', sans-serif; color: #1a1a2e; line-height: 1.6; }}
        .header {{
            background: linear-gradient(135deg, #4f46e5, #7c3aed);
            color: white; padding: 48px 40px; position: relative;
        }}
        .header h1 {{ font-family: 'DM Serif Display', serif; font-size: 28px; margin-bottom: 4px; }}
        .header p {{ opacity: 0.85; font-size: 14px; }}
        .risk-badge {{
            display: inline-block; margin-top: 16px; padding: 8px 20px;
            border-radius: 8px; font-weight: 700; font-size: 18px;
            background: {risk_color}; color: white;
        }}
        .content {{ padding: 32px 40px; max-width: 800px; }}
        .section {{ margin: 28px 0; }}
        .section h2 {{ font-family: 'DM Serif Display', serif; color: #1e1b4b; font-size: 22px; margin-bottom: 12px; border-bottom: 2px solid #e2e8f0; padding-bottom: 8px; }}
        .recommendation {{
            display: inline-block; padding: 6px 16px; border-radius: 6px;
            font-weight: 700; background: {rec_color}; color: white; font-size: 14px;
        }}
        .clause-card {{
            border: 1px solid #e2e8f0; border-radius: 10px; margin: 16px 0;
            padding: 20px; page-break-inside: avoid;
        }}
        .clause-header {{ display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }}
        .clause-risk {{ padding: 3px 10px; border-radius: 4px; color: white; font-size: 11px; font-weight: 700; text-transform: uppercase; }}
        .clause-title {{ font-weight: 700; font-size: 15px; }}
        .clause-category {{ font-size: 12px; color: #6b7280; margin-left: auto; }}
        blockquote {{ background: #f8fafc; border-left: 3px solid #6366f1; padding: 10px 14px; margin: 10px 0; font-size: 13px; color: #475569; font-style: italic; }}
        .label {{ font-weight: 700; font-size: 12px; color: #4f46e5; text-transform: uppercase; letter-spacing: 0.5px; margin: 10px 0 4px; }}
        .footer {{ text-align: center; padding: 24px; color: #9ca3af; font-size: 12px; border-top: 1px solid #e2e8f0; margin-top: 32px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>◆ LexGuard Contract Analysis Report</h1>
        <p>Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
        <p>Document type: {summary.get('document_type', 'Legal Document')}</p>
        <div class="risk-badge">
            Overall Risk: {summary.get('overall_risk_score', 0)}/100 — {risk_level.upper()}
        </div>
    </div>

    <div class="content">
        <div class="section">
            <h2>Executive Summary</h2>
            <p>{summary.get('executive_summary', 'No summary available.')}</p>
            <div style="margin-top:16px">
                <span class="label">Recommendation</span><br>
                <span class="recommendation">{recommendation.replace('_', ' ')}</span>
                <p style="margin-top:8px;color:#475569;font-size:14px">{summary.get('signing_reasoning', '')}</p>
            </div>
        </div>

        <div class="section">
            <h2>Top Concerns</h2>
            <ol style="padding-left:20px">{top_concerns_html}</ol>
        </div>

        {category_breakdown_html}

        <div class="section">
            <h2>Clause-by-Clause Analysis</h2>
            {clauses_html}
        </div>
    </div>

    <div class="footer">
        <p>◆ LexGuard — AI Contract Intelligence · This is not legal advice.</p>
        <p>Generated by LexGuard AI · {datetime.now().strftime('%Y')}</p>
    </div>
</body>
</html>"""
    return html


def _render_clause_html(clause: dict) -> str:
    """Render a single clause as an HTML card."""
    risk_level = clause.get("risk_level", "neutral")
    risk_colors = {
        "critical": "#ef4444",
        "high": "#f59e0b",
        "medium": "#3b82f6",
        "low": "#22c55e",
        "neutral": "#6b7280",
    }
    color = risk_colors.get(risk_level, "#6b7280")

    red_flags_html = ""
    for flag in clause.get("red_flags", []):
        red_flags_html += f'<li style="color:#dc2626;font-size:13px">{flag}</li>'

    tips_html = ""
    for tip in clause.get("negotiation_tips", []):
        tips_html += f'<li style="font-size:13px;color:#374151">{tip}</li>'

    return f"""
    <div class="clause-card">
        <div class="clause-header">
            <span class="clause-risk" style="background:{color}">{risk_level.upper()}</span>
            <span class="clause-title">{clause.get('title', 'Unnamed Clause')}</span>
            <span class="clause-category">{clause.get('category', 'other').replace('_', ' ').title()}</span>
        </div>
        <blockquote>{clause.get('original_text', '')[:400]}</blockquote>
        <div class="label">What this means for you</div>
        <p style="font-size:14px;color:#1e293b">{clause.get('plain_english', '')}</p>
        {'<div class="label">Red Flags</div><ul style="padding-left:18px">' + red_flags_html + '</ul>' if red_flags_html else ''}
        {'<div class="label">Negotiation Tips</div><ul style="padding-left:18px">' + tips_html + '</ul>' if tips_html else ''}
        <div class="label">Industry Standard</div>
        <p style="font-size:13px;color:#475569">{clause.get('industry_standard', 'N/A')}</p>
        <div class="label">Real-World Scenario</div>
        <p style="font-size:13px;color:#475569">{clause.get('scenario_consequences', 'N/A')}</p>
    </div>
    """


def _score_color(score: int) -> str:
    if score > 70:
        return "#ef4444"
    if score > 50:
        return "#f59e0b"
    if score > 30:
        return "#3b82f6"
    return "#22c55e"
