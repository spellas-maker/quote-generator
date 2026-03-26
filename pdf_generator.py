"""
Wandercraft Quote PDF Generator
Supports: Capital Purchase, Leasing, Rental, Services Only (Ad-Hoc & Annual)
"""
import io, os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, KeepTogether)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.platypus import Image as RLImage

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "static", "logo.png")

# ── Brand colours ─────────────────────────────────────────────────────────────
DARK_BLUE  = colors.Color(0.0,   0.125, 0.376)
MID_GREEN  = colors.Color(0.216, 0.337, 0.137)
LIGHT_BLUE = colors.Color(0.706, 0.776, 0.906)
PALE_BLUE  = colors.Color(0.93,  0.95,  0.99)
PALE_GREEN = colors.Color(0.97,  0.98,  0.93)
WHITE = colors.white
BLACK = colors.black

# ── Page layout ───────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = A4
L = R = 14 * mm
T = B = 14 * mm
IW = PAGE_W - L - R   # inner width


# ═══════════════════════════════════════════════════════════════════════════════
# Styles
# ═══════════════════════════════════════════════════════════════════════════════
def _styles():
    base = getSampleStyleSheet()
    def ps(n, **kw):
        return ParagraphStyle(n, parent=base["Normal"], **kw)
    return {
        "normal":      ps("wc_normal",  fontSize=8,   leading=11),
        "small":       ps("wc_small",   fontSize=7,   leading=10),
        "bold":        ps("wc_bold",    fontSize=8,   leading=11, fontName="Helvetica-Bold"),
        "bold_right":  ps("wc_br",      fontSize=9,   leading=12, fontName="Helvetica-Bold", alignment=TA_RIGHT),
        "white_hd":    ps("wc_whd",     fontSize=9,   leading=12, fontName="Helvetica-Bold", textColor=WHITE),
        "white_sm":    ps("wc_wsm",     fontSize=8,   leading=11, textColor=WHITE),
        "white_price": ps("wc_wp",      fontSize=11,  leading=14, fontName="Helvetica-Bold", textColor=WHITE, alignment=TA_RIGHT),
        "green_hd":    ps("wc_ghd",     fontSize=7.5, leading=10, fontName="Helvetica-Bold", textColor=WHITE),
        "note":        ps("wc_note",    fontSize=7.5, leading=11),
        "addr":        ps("wc_addr",    fontSize=7.5, leading=11, textColor=colors.Color(0.3,0.3,0.3)),
        "label":       ps("wc_lbl",     fontSize=7,   leading=9,  textColor=colors.Color(0.45,0.45,0.45)),
        "footer_c":    ps("wc_fc",      fontSize=7,   leading=9,  alignment=TA_CENTER),
        "section_hd":  ps("wc_shd",     fontSize=8,   leading=11, fontName="Helvetica-Bold", textColor=DARK_BLUE),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# Common building blocks
# ═══════════════════════════════════════════════════════════════════════════════
def _header(data, s):
    logo = RLImage(LOGO_PATH, width=55*mm, height=10*mm)
    addr = Paragraph("Wandercraft Inc.<br/>345 Park Avenue South<br/>10011 New York City, NY", s["addr"])
    logo_block = Table([[logo],[addr]], colWidths=[IW*0.55])
    logo_block.setStyle(TableStyle([
        ("LEFTPADDING",(0,0),(-1,-1),0), ("RIGHTPADDING",(0,0),(-1,-1),0),
        ("TOPPADDING",(0,0),(-1,-1),1),  ("BOTTOMPADDING",(0,0),(-1,-1),1),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
    ]))
    date_tbl = Table([
        [Paragraph("<b>Date</b>", s["bold"]),     Paragraph(data.get("date",""), s["normal"])],
        [Paragraph("<b>Currency</b>", s["bold"]), Paragraph(data.get("currency","USD"), s["normal"])],
    ], colWidths=[22*mm, 30*mm], rowHeights=[6*mm,6*mm])
    date_tbl.setStyle(TableStyle([
        ("LEFTPADDING",(0,0),(-1,-1),2),("RIGHTPADDING",(0,0),(-1,-1),2),
        ("TOPPADDING",(0,0),(-1,-1),1), ("BOTTOMPADDING",(0,0),(-1,-1),1),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
    ]))
    row = Table([[logo_block, date_tbl]], colWidths=[IW*0.55, IW*0.45])
    row.setStyle(TableStyle([
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),0),
    ]))
    return row


def _partner_box(data, s):
    p = data.get("partner", {})
    c = data.get("contact", {})
    partner_lines = f"<b>{p.get('name','')}</b><br/>{p.get('address','').replace(chr(10),'<br/>')}"
    if p.get("cnpj"):      partner_lines += f"<br/><b>CNPJ:</b> {p['cnpj']}"
    if p.get("state_reg"): partner_lines += f"<br/><b>State Reg.:</b> {p['state_reg']}"
    if p.get("mun_reg"):   partner_lines += f"<br/><b>Municipal Reg.:</b> {p['mun_reg']}"
    contact_lines = ""
    if c.get("name"):  contact_lines += f"<b>{c['name']}</b><br/>"
    if c.get("title"): contact_lines += f"{c['title']}<br/>"
    if c.get("email"): contact_lines += f"{c['email']}<br/>"
    if c.get("phone"): contact_lines += f"{c['phone']}"
    t = Table([
        [Paragraph("Partner", s["white_hd"]),  Paragraph("Site Contact", s["white_hd"])],
        [Paragraph(partner_lines, s["normal"]), Paragraph(contact_lines,  s["normal"])],
    ], colWidths=[IW*0.55, IW*0.45])
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),DARK_BLUE),
        ("BACKGROUND",(0,1),(-1,-1),WHITE),
        ("GRID",(0,0),(-1,-1),0.5,BLACK),
        ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
        ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
    ]))
    return t


def _total_row(label, amount_str, s, bg=DARK_BLUE):
    t = Table([[Paragraph(label, s["white_hd"]), Paragraph(amount_str, s["white_price"])]],
              colWidths=[IW*0.82, IW*0.18])
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1),bg),
        ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("ALIGN",(1,0),(1,0),"RIGHT"),
    ]))
    return t


def _section_header(title, s):
    t = Table([[Paragraph(title, s["white_hd"])]], colWidths=[IW])
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1),DARK_BLUE),
        ("LEFTPADDING",(0,0),(-1,-1),6),
        ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
    ]))
    return t


def _note_box(title, body_html, s, bg=PALE_GREEN, border=MID_GREEN):
    hdr = Table([[Paragraph(title, s["green_hd"])]], colWidths=[IW])
    hdr.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1),MID_GREEN),
        ("LEFTPADDING",(0,0),(-1,-1),8),
        ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
    ]))
    body = Table([[Paragraph(body_html, s["note"])]], colWidths=[IW])
    body.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1),bg),
        ("LEFTPADDING",(0,0),(-1,-1),8),("RIGHTPADDING",(0,0),(-1,-1),8),
        ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
        ("BOX",(0,0),(-1,-1),0.5,border),
    ]))
    return [hdr, body]


def _service_table(rows, s):
    """rows: list of [name, description, price_str]"""
    header = [Paragraph("Service", s["white_hd"]),
              Paragraph("Description", s["white_hd"]),
              Paragraph("Price", s["white_hd"])]
    data = [header] + [
        [Paragraph(r[0], s["bold"]),
         Paragraph(r[1], s["normal"]),
         Paragraph(r[2], s["bold_right"])]
        for r in rows
    ]
    t = Table(data, colWidths=[IW*0.33, IW*0.49, IW*0.18])
    style = [
        ("BACKGROUND",(0,0),(-1,0),DARK_BLUE),
        ("BACKGROUND",(0,1),(-1,-1),WHITE),
        ("GRID",(0,0),(-1,-1),0.5,BLACK),
        ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
        ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("ALIGN",(2,0),(2,-1),"RIGHT"),
    ]
    for i in range(1, len(data)):
        bg = WHITE if i % 2 == 1 else PALE_BLUE
        style.append(("BACKGROUND",(0,i),(-1,i),bg))
    t.setStyle(TableStyle(style))
    return t


# ── Service descriptions by tier ──────────────────────────────────────────────
SVC_DESC = {
    "tier1_us": (
        "– Preventative maintenance (min. 2 on-site interventions/year, "
        "frequency based on utilization level)<br/>"
        "– Corrective maintenance incl. repair, response time 24 hours, "
        "solution under a week<br/>"
        "– Regular onsite visits to provide clinical support &amp; adoption, "
        "and remote clinical support as needed<br/>"
        "– Training of up to 2 therapists per year<br/>"
        "– Planned software upgrades on the device<br/>"
        "<i>No additional fees – all parts &amp; travel included</i>"
    ),
    "tier1_remote": (
        "– Preventative maintenance incl. max 2 on-site interventions/year<br/>"
        "– Corrective maintenance incl. repair, response time under 48 hours, "
        "on-site solution under 3 weeks<br/>"
        "– Remote technical support, response time under 48 hours<br/>"
        "– Planned software upgrades on the device<br/>"
        "– Remote clinical support by a Wandercraft licensed PT<br/>"
        "– Re-training of up to 2 therapists/year &amp; "
        "certification of up to 4 therapists<br/>"
        "– Onsite device operation &amp; clinical support (max 2 times/year)<br/>"
        "<i>No additional fees – all parts &amp; travel included</i>"
    ),
    "tier2_us": (
        "– Preventative maintenance (min. 2 on-site interventions/year, "
        "frequency based on utilization level)<br/>"
        "– Corrective maintenance incl. repair, response time 24 hours, "
        "solution under a week<br/>"
        "– Remote technical support<br/>"
        "– Planned software upgrades on the device<br/>"
        "<i>No additional fees – all parts &amp; travel included</i>"
    ),
    "tier2_remote": (
        "– Preventative maintenance incl. max 2 on-site interventions/year<br/>"
        "– Corrective maintenance incl. repair, response time under 48 hours, "
        "solution under 3 weeks<br/>"
        "– Remote technical support, response time under 48 hours<br/>"
        "– Planned software upgrades on the device<br/>"
        "<i>No additional fees – all parts &amp; travel included</i>"
    ),
}

def _tier_label(svc_type):
    return {
        "tier1_us":     "Tier 1 (US)",
        "tier1_remote": "Tier 1 (Remote)",
        "tier2_us":     "Tier 2 (US)",
        "tier2_remote": "Tier 2 (Remote)",
    }.get(svc_type, "Tier 1")

def _tier_default_price(svc_type):
    return {
        "tier1_us":     25000,
        "tier1_remote": 25000,
        "tier2_us":     17000,
        "tier2_remote": 19000,
    }.get(svc_type, 25000)

def _tier_desc(svc_type):
    return SVC_DESC.get(svc_type, SVC_DESC["tier1_us"])

def _is_annual(svc_type):
    return svc_type in ("tier1_us", "tier1_remote", "tier2_us", "tier2_remote")

def _additional_services_ref(s):
    rows = [
        ["Training – 6 therapists", "Clinical Specialist on-site, up to 6 operators", "$10,000"],
        ["Training – 4 therapists", "Clinical Specialist on-site, up to 4 operators", "$8,000"],
        ["Training – 2 therapists", "Clinical Specialist on-site, up to 2 operators", "$6,000"],
    ]
    return [Spacer(1,4*mm), _section_header("Additional Services – On Demand", s),
            _service_table(rows, s)]


def _signature_block(data, s):
    rep = data.get("rep", {})
    def lv(lbl, val=""):
        v = f'<font size="8"><b>{val}</b></font>' if val else " "
        return Paragraph(f'<font size="7" color="#737373">{lbl}</font><br/>{v}', s["normal"])

    t = Table([
        [Paragraph("Quote Issued By", s["white_hd"]),
         Paragraph("Accepted &amp; Signed By", s["white_hd"])],
        [lv("Name",  rep.get("name","")),           lv("Name")],
        [lv("Title", rep.get("title","")),           lv("Title / Organisation")],
        [lv("Date",  data.get("date","")),           lv("Signed Date")],
        [lv("Signature"),                            lv("Signature")],
    ], colWidths=[IW*0.5, IW*0.5], rowHeights=[None,None,None,None,16*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),DARK_BLUE),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE,PALE_BLUE]),
        ("BOX",(0,0),(-1,-1),0.5,BLACK),
        ("INNERGRID",(0,0),(-1,-1),0.5,colors.Color(0.8,0.8,0.8)),
        ("LINEAFTER",(0,0),(0,-1),1.0,colors.Color(0.6,0.6,0.6)),
        ("LEFTPADDING",(0,0),(-1,-1),8),("RIGHTPADDING",(0,0),(-1,-1),8),
        ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
    ]))
    return t


def _footer(data, s):
    rep = data.get("rep", {})
    parts = [x for x in [rep.get("email",""), rep.get("phone",""), "wandercraft.health"] if x]
    t = Table([[Paragraph("  |  ".join(parts), s["footer_c"])]], colWidths=[IW])
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1),LIGHT_BLUE),
        ("LEFTPADDING",(0,0),(-1,-1),6),
        ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
    ]))
    return t


def _fmt(n):
    """Format number as currency string."""
    try:
        return f"${int(n):,}"
    except Exception:
        return str(n)


# ═══════════════════════════════════════════════════════════════════════════════
# Quote type renderers
# ═══════════════════════════════════════════════════════════════════════════════

def _build_capital_purchase(data, story, s):
    eq   = data.get("equipment", {})
    svc  = data.get("support", {})
    trn  = data.get("training", {})
    inst = data.get("installation", {})

    unit_price  = float(eq.get("unit_price", 205000))
    num_devices = int(eq.get("num_devices", 1))
    discount    = float(eq.get("discount", 0))
    device_total = unit_price * num_devices - discount

    # ── Equipment section ──────────────────────────────────────────────────
    story.append(_section_header("Capital Purchase – Atalante X Exoskeleton", s))

    accessories = (
        "– WanderTouch tablet<br/>"
        "– WanderBench to sit &amp; move the exoskeleton<br/>"
        "– Transport crate, replacement batteries, charger<br/>"
        "– 2 jackets &amp; wedges for customized patient sizes<br/>"
        "<i>Tether system not included</i><br/>"
        "Deployed with embedded software in the WanderTouch tablet, "
        "opening access to patients' session reports and usage data."
    )
    price_note = _fmt(device_total)
    if num_devices > 1:
        price_note = f"{_fmt(unit_price)} × {num_devices}"
        if discount:
            price_note += f"<br/>Discount: –{_fmt(discount)}<br/><b>{_fmt(device_total)}</b>"

    eq_rows = [[
        f"Atalante X Self-Balanced Walking Exoskeleton<br/>incl. Accessories" + (f" × {num_devices}" if num_devices > 1 else ""),
        accessories,
        price_note,
    ]]
    if trn.get("include"):
        num_t = int(trn.get("num_therapists", 6))
        trn_price = float(trn.get("price", 10000))
        eq_rows.append([
            "Initial Training",
            f"Clinical Specialist (PT) on-site, training up to {num_t} therapists, associated travel cost",
            _fmt(trn_price),
        ])
    story.append(_service_table(eq_rows, s))

    cap_total = device_total + (float(trn.get("price",0)) if trn.get("include") else 0)
    story.append(_total_row("Total Capital Purchase", _fmt(cap_total), s))
    story.append(Spacer(1, 4*mm))

    # ── Support section ────────────────────────────────────────────────────
    if _is_annual(svc.get("type","")):
        st         = svc["type"]
        tier_label = _tier_label(st)
        svc_price  = float(svc.get("price", _tier_default_price(st)))
        yrs        = int(svc.get("duration_years", 1))
        label_suffix = " – Yearly (Year 1)" if yrs == 1 else f" – Yearly over {yrs} years"
        story.append(_section_header("Support Services", s))
        story.append(_service_table([[
            f"Wandercare {tier_label} Support{label_suffix}",
            _tier_desc(st),
            _fmt(svc_price),
        ]], s))
        op_total = svc_price * yrs
        story.append(_total_row(
            "Total Operating Expense" + (f" ({yrs} years)" if yrs > 1 else ""),
            _fmt(op_total), s))
        story.append(Spacer(1, 4*mm))

    # ── Installation ───────────────────────────────────────────────────────
    if inst.get("include"):
        inst_price = float(inst.get("price", 5000))
        story.append(_section_header("Configuration &amp; Installation", s))
        story.append(_service_table([[
            "Installation &amp; Shipping",
            "Configuration of Atalante in the Partner facility. "
            "Installation &amp; Shipping by a Wandercraft Engineer incl. shipping to site.",
            _fmt(inst_price),
        ]], s))
        story.append(Spacer(1, 2*mm))

    # ── Grand Total Year 1 ─────────────────────────────────────────────────
    grand = cap_total
    if _is_annual(svc.get("type","")):
        grand += float(svc.get("price",0))
    if inst.get("include"):
        grand += float(inst.get("price",5000))
    story.append(_total_row("Total Payment – Year 1", _fmt(grand), s))


def _build_rental(data, story, s):
    eq   = data.get("equipment", {})
    svc  = data.get("support", {})
    trn  = data.get("training", {})
    inst = data.get("installation", {})

    monthly       = float(eq.get("monthly_rate", 7000))
    disc_monthly  = eq.get("discounted_rate")
    duration_mo   = int(eq.get("duration_months", 12))
    effective_rate = float(disc_monthly) if disc_monthly else monthly
    rental_total   = effective_rate * duration_mo

    story.append(_section_header("Rental of Atalante X Exoskeleton &amp; Services", s))

    rental_desc = (
        "– WanderTouch tablet<br/>"
        "– WanderBench to sit &amp; move the exoskeleton<br/>"
        "– Transport crate, replacement batteries, charger<br/>"
        "– 2 jackets &amp; wedges for customized patient sizes<br/>"
        "Rental fee includes: Warranty on any manufacturing defect, Preventative maintenance "
        "(min. one intervention every 6 months), Corrective maintenance (response time 24 h, "
        "solution under 72 h), Remote technical support, Bi-Monthly Onsite Clinical support "
        "from a Wandercraft PT Specialist."
    )

    rental_rows = [[
        "Monthly Rental – Atalante X (2.5) Self-Balanced Walking Exoskeleton, 12 DoF",
        rental_desc,
        _fmt(monthly),
    ]]
    if disc_monthly:
        rental_rows.append(["Discounted Rental Rate", "", _fmt(disc_monthly)])
    rental_rows.append([
        f"{duration_mo}-Month Rental Device incl. Maintenance &amp; Clinical Support",
        "",
        _fmt(rental_total),
    ])
    story.append(_service_table(rental_rows, s))

    trn_price  = float(trn.get("price",10000)) if trn.get("include") else 0
    num_t      = int(trn.get("num_therapists",6)) if trn.get("include") else 0
    inst_price = float(inst.get("price",5000))   if inst.get("include") else 0

    if trn.get("include"):
        story.append(_section_header("Initial Training", s))
        story.append(_service_table([[
            "Wandercraft Clinical Specialist on-site",
            f"Training up to {num_t} therapists (3–5 days)",
            _fmt(trn_price),
        ]], s))

    if inst.get("include"):
        story.append(_section_header("Installation &amp; Shipping", s))
        story.append(_service_table([[
            "Configuration &amp; Shipping",
            "Configuration of Atalante in the Partner facility incl. shipping to site and on-site configuration with a Wandercraft Engineer (~0.5 day)",
            _fmt(inst_price),
        ]], s))

    grand_yr1 = rental_total + trn_price + inst_price
    story.append(_total_row(f"Total – {duration_mo}-Month Rental, Support Services &amp; Training/Installation",
                            _fmt(grand_yr1), s))
    story.append(Spacer(1, 4*mm))

    # ── Post-Rental Purchase Option ────────────────────────────────────────
    if eq.get("post_rental_purchase"):
        story.append(_section_header("Post-Rental Phase – Capital Purchase Option", s))
        cap_price  = float(eq.get("unit_price", 205000))
        deduction  = rental_total
        net_cap    = cap_price - deduction
        st         = svc.get("type","tier1_us")
        tier_label = _tier_label(st)
        svc_price  = float(svc.get("price", _tier_default_price(st)))

        post_rows = [
            ["Atalante X Capital Purchase Price", "", _fmt(cap_price)],
            ["Rental-Exclusive Deduction", "Full rental amount deducted from purchase price", f"(–{_fmt(deduction)})"],
            [f"Wandercare {tier_label} Support – Billed Yearly", _tier_desc(st), _fmt(svc_price)],
        ]
        story.append(_service_table(post_rows, s))
        story.append(_total_row("Total Capital Purchase + Annual Services", _fmt(net_cap + svc_price), s))


def _build_leasing(data, story, s):
    eq   = data.get("equipment", {})
    svc  = data.get("support", {})
    trn  = data.get("training", {})
    inst = data.get("installation", {})

    monthly      = float(eq.get("monthly_rate", 0))
    duration_mo  = int(eq.get("duration_months", 36))
    total_lease  = monthly * duration_mo
    residual     = float(eq.get("residual_value", 1))   # end-of-lease purchase option

    story.append(_section_header("Leasing – Atalante X Exoskeleton", s))

    lease_desc = (
        "Lease of Atalante X Self-Balanced Walking Exoskeleton incl. all accessories:<br/>"
        "– WanderTouch tablet, WanderBench, transport crate, replacement batteries, charger<br/>"
        "– 2 jackets &amp; wedges for customized patient sizes<br/>"
        "– Deployed with embedded software in WanderTouch tablet"
    )
    lease_rows = [
        ["Monthly Lease Payment", lease_desc, _fmt(monthly)],
        [f"Total over {duration_mo} months ({duration_mo//12} year{'s' if duration_mo//12>1 else ''})", "", _fmt(total_lease)],
    ]
    if residual:
        lease_rows.append(["End-of-Lease Purchase Option", "Optional buyout at end of lease term", _fmt(residual)])
    story.append(_service_table(lease_rows, s))

    trn_price  = float(trn.get("price",10000)) if trn.get("include") else 0
    num_t      = int(trn.get("num_therapists",6)) if trn.get("include") else 0
    inst_price = float(inst.get("price",5000))   if inst.get("include") else 0

    if trn.get("include"):
        story.append(Spacer(1,2*mm))
        story.append(_section_header("Initial Training", s))
        story.append(_service_table([[
            "Wandercraft Clinical Specialist on-site",
            f"Training up to {num_t} therapists, associated travel cost",
            _fmt(trn_price),
        ]], s))

    if inst.get("include"):
        story.append(Spacer(1,2*mm))
        story.append(_section_header("Installation &amp; Shipping", s))
        story.append(_service_table([[
            "Installation &amp; Shipping",
            "Wandercraft Engineer on-site, incl. shipping to site",
            _fmt(inst_price),
        ]], s))

    if _is_annual(svc.get("type","")):
        st         = svc["type"]
        tier_label = _tier_label(st)
        svc_price  = float(svc.get("price", _tier_default_price(st)))
        story.append(Spacer(1,2*mm))
        story.append(_section_header("Annual Support Services", s))
        story.append(_service_table([[
            f"Wandercare {tier_label} Support – Billed Yearly",
            _tier_desc(st),
            _fmt(svc_price)+"/yr",
        ]], s))

    grand = monthly + trn_price + inst_price + (float(svc.get("price",0)) if _is_annual(svc.get("type","")) else 0)
    story.append(_total_row("Total – Year 1 (First Monthly Payment + Training + Installation + Support)", _fmt(grand), s))


def _build_services_only(data, story, s):
    svc = data.get("support", {})

    if svc.get("type") == "adhoc":
        story.append(_section_header("Ad-Hoc Repair &amp; Maintenance Intervention", s))
        desc = svc.get("description", "")
        price = float(svc.get("price", 0))
        story.append(_service_table([[
            "Ad-Hoc Repair &amp;<br/>Maintenance Intervention",
            desc,
            _fmt(price),
        ]], s))
        story.append(_total_row("Total Due", _fmt(price), s))
        story.append(Spacer(1,4*mm))

        # Scope clarifications
        scope = svc.get("excludes","")
        if scope:
            for el in _note_box("⚠  Scope Clarifications", scope, s):
                story.append(el)
            story.append(Spacer(1,4*mm))

    elif _is_annual(svc.get("type","")):
        st         = svc["type"]
        tier_label = _tier_label(st)
        svc_price  = float(svc.get("price", _tier_default_price(st)))
        yrs        = int(svc.get("duration_years", 1))

        story.append(_section_header(f"Annual Support Services – Wandercare {tier_label}", s))
        story.append(_service_table([[
            f"Wandercare {tier_label} Support<br/>Billed Annually",
            _tier_desc(st),
            f"{_fmt(svc_price)}/yr",
        ]], s))
        if yrs > 1:
            story.append(_total_row(f"Total over {yrs} years", _fmt(svc_price * yrs), s))
        else:
            story.append(_total_row("Total Due (Year 1)", _fmt(svc_price), s))
        story.append(Spacer(1,4*mm))


# ═══════════════════════════════════════════════════════════════════════════════
# Main entry point
# ═══════════════════════════════════════════════════════════════════════════════
def generate_quote(data) -> bytes:
    s = _styles()
    buf = io.BytesIO()

    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=L, rightMargin=R,
                            topMargin=T, bottomMargin=B)
    story = []

    # Header
    story.append(_header(data, s))
    story.append(Spacer(1, 4*mm))

    # Partner box
    story.append(_partner_box(data, s))
    story.append(Spacer(1, 5*mm))

    # Quote body
    qt = data.get("quote_type", "capital_purchase")
    if qt == "capital_purchase":
        _build_capital_purchase(data, story, s)
    elif qt == "rental":
        _build_rental(data, story, s)
    elif qt == "leasing":
        _build_leasing(data, story, s)
    elif qt == "services_only":
        _build_services_only(data, story, s)

    # Additional services reference (not for services_only)
    if qt != "services_only":  # noqa
        for el in _additional_services_ref(s):
            story.append(el)

    story.append(Spacer(1, 5*mm))

    # Payment terms
    terms = data.get("payment_terms", "")
    validity = data.get("validity_months", 3)
    if terms:
        story.append(Paragraph(
            f"<b>Note:</b><br/>{terms}<br/>"
            f"This quote sets forth terms Wandercraft will uphold for {validity} month{'s' if validity!=1 else ''} "
            f"starting at the date mentioned above. Details &amp; conditions available in Wandercraft general Terms &amp; Services.",
            s["note"]))
        story.append(Spacer(1, 5*mm))

    # Signature block
    story.append(_signature_block(data, s))
    story.append(Spacer(1, 4*mm))

    # Footer
    story.append(_footer(data, s))

    doc.build(story)
    return buf.getvalue()
