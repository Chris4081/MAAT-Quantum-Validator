"""Standalone, self-describing exports, generated from the original input."""

import csv, io, json, textwrap, re, platform
import numpy as np
from ..bounds import REG
from ..states import encoded

MIME = {
    "pdf": "application/pdf",
    "md": "text/markdown",
    "json": "application/json",
    "csv": "text/csv",
    "tex": "application/x-tex",
}
LIMIT = "Necessary conditions only. Passing does not establish representability. Python evaluations are not Lean proofs."


def native(x):
    if isinstance(x, np.ndarray):
        return encoded(x)
    if isinstance(x, complex):
        return encoded(x)
    if isinstance(x, np.generic):
        return x.item()
    raise TypeError("Unsupported report value")


def dumps(x):
    return json.dumps(
        x, ensure_ascii=False, allow_nan=False, default=native, separators=(",", ":")
    )


def document(r):
    obj = r.dump()
    obj.update(
        theorems={t["id"]: REG[t["id"]] for t in r.checks},
        limitations=LIMIT,
        runtime=dict(python=platform.python_version(), numpy=np.__version__),
    )
    return obj


def rows(a):
    yield (
        "Run",
        f"MQV {a['version']}  /  N = 4  /  d = {a['d']}  /  {a['kind']}  /  pure = {a['pure']}",
    )
    yield "Scope", LIMIT
    yield (
        "Method",
        a["evaluation"]
        + ". Tolerance applies to numerical comparisons. Exact state ratios refer to the binary64 ray.",
    )
    yield "Convention", dumps(a["normalization"])
    yield (
        "Purities",
        f"p1 = {a['purity_1']}    p2 = {a['purity_2']}    absolute uncertainties = {a['uncertainty']}",
    )
    yield (
        "Boundary",
        f"Ceiling = {a['bound']}    ceiling - p2 = {a['distance']}    affine interval = {a['affine_interval']}",
    )
    yield "Results", dumps(a["counts"])
    for c in a["checks"]:
        t = REG[c["id"]]
        margin = "n/a" if c["margin"] is None else "%.8g" % c["margin"]
        yield c["status"], f"{t['id']}  /  {t['name']}  /  margin {margin}  {c['note']}"
    for i, t in a["theorems"].items():
        yield (
            i,
            f"{t['formula']}  [{t['status']}]  {t['assumptions']}  {t['field']}  /  {t['reference']}  /  {t['theorem'] or 'no Lean link'}",
        )
    for k in [
        "runtime",
        "global_window",
        "channels",
        "sector_matrix",
        "exact",
        "occupations",
        "entropy",
        "spectra",
        "pair",
        "blocks",
        "W",
        "deletion",
        "hole",
        "inputs",
    ]:
        if a.get(k) is not None:
            yield k, dumps(a[k])


def ascii_math(text):
    for old, new in zip("₀₁₂₃₄₅₆₇₈₉", "0123456789"):
        text = text.replace(old, new)
    for old, new in {
        "γ": "gamma",
        "§": " Sec. ",
        "¹": "^1",
        "½": "1/2",
        "Δ": "Delta",
        "ρ": "rho",
        "ᵢ": "_i",
        "ⱼ": "_j",
        "–": "-",
        "⁵": "^5",
        "⁸": "^8",
        "ₕ": "_h",
        "ₖ": "_k",
        "ₙ": "_n",
        "≈": "~",
        "∧": " wedge ",
        "‖": "||",
        "π": "pi",
        "²": "^2",
        "³": "^3",
        "ℂ": "C",
        "ℝ": "R",
        "≤": "<=",
        "≥": ">=",
        "−": "-",
        "Σ": "sum ",
        "Λ": "Lambda",
        "†": "*",
        "→": "->",
        "•": "/",
        "√": "sqrt",
        "λ": "lambda",
        "δ": "delta",
        "μ": "mu",
        "ℓ": "ell",
        "∈": " in ",
        "×": "x",
    }.items():
        text = text.replace(old, new)
    return text.encode("ascii", "backslashreplace").decode()


def pdf(records, report):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.pagesizes import A4

    buf = io.BytesIO()
    c = Canvas(buf, pagesize=A4, pageCompression=1)
    c.setTitle("MAAT Quantum Validator | Consistency report")
    c.setAuthor("MAAT Quantum Validator")
    navy = "#12202B"

    def page(first):
        if not first:
            c.showPage()
        c.setFillColor(navy)
        c.rect(0, 753, 596, 90, fill=1, stroke=0)
        c.setFillColor("#69E4CC")
        c.setFont("Helvetica-Bold", 9)
        c.drawString(40, 812, "M A A T    /    Q U A N T U M    V A L I D A T O R")
        c.setFillColor("#FFFFFF")
        c.setFont("Helvetica-Bold", 20)
        c.drawString(40, 779, "Fermionic consistency report")
        c.setFillColor("#4E646E")
        c.setFont("Helvetica", 8)
        c.drawString(
            40, 27, "MQV    /    Local evaluation     +     Necessary conditions only"
        )
        c.drawRightString(552, 27, str(c.getPageNumber()))
        return 726

    y = page(True)

    def display(k):
        x = report[k]
        return "Unavailable" if x is None else f"{x:.8f}"

    c.setFillColor("#EFF6F5")
    c.roundRect(40, 661, 512, 70, 7, fill=1, stroke=0)
    for i, (label, k, exact) in enumerate(
        [
            ("ONE-BODY PURITY", "purity_1", "p1"),
            ("TWO-BODY PURITY", "purity_2", "p2"),
            ("BOUNDARY MARGIN", "distance", ""),
        ]
    ):
        x = 54 + i * 168
        c.setFillColor("#225957")
        c.setFont("Helvetica-Bold", 8)
        c.drawString(x, 711, label)
        c.setFillColor(navy)
        c.setFont("Helvetica-Bold", 15)
        c.drawString(x, 688, display(k))
        c.setFont("Helvetica", 8)
        value = report["exact"].get(exact, "")
        c.drawString(x, 673, value if len(value) < 25 else "See the exact data below")
    y = 635
    stages = {
        "Run": "01   Conditions and scope",
        "runtime": "04   Numerical record and input",
    }
    statuses = {"PASS", "FAIL", "INCONCLUSIVE", "RESEARCH", "NOT APPLICABLE"}
    seen = set()
    for key, text in records:
        stage = stages.get(key)
        if key in statuses:
            stage = "02   Outcomes"
        if key in REG:
            stage = "03   Mathematical conditions"
        if stage and stage not in seen:
            if y < 140:
                y = page(False)
            seen.add(stage)
            c.setFillColor(navy)
            c.setFont("Helvetica-Bold", 12)
            c.drawString(40, y, stage)
            y -= 21
        lines = textwrap.wrap(ascii_math(text), 87, break_on_hyphens=False)
        if y - 12 * min(len(lines), 5) < 48:
            y = page(False)
        for n, line in enumerate(lines):
            if y < 50:
                y = page(False)
            if not n:
                c.setFillColor(
                    {
                        "FAIL": "#A33030",
                        "RESEARCH": "#4054AE",
                        "INCONCLUSIVE": "#8F5A0C",
                    }.get(key, "#086559")
                )
                c.setFont("Helvetica-Bold", 8)
                c.drawString(40, y, key)
            c.setFillColor(navy)
            c.setFont("Courier", 8)
            c.drawString(134, y, line)
            y -= 12
        y -= 6
    c.save()
    return buf.getvalue()


def export(r, fmt):
    a = document(r)
    if fmt == "json":
        return dumps(a).encode()
    records = list(rows(a))
    if fmt == "pdf":
        return pdf(records, a)
    if fmt == "csv":
        f = io.StringIO()
        out = csv.writer(f)
        out.writerow(["section", "value"])
        for key, text in records:
            for n in range(0, len(text), 30000):
                cell = text[n : n + 30000]
                out.writerow(
                    [
                        key if n == 0 else "continued",
                        ("'" + cell) if re.match(r"\s*[=+@-]", cell) else cell,
                    ]
                )
        return f.getvalue().encode("utf-8-sig")
    if fmt == "md":
        return (
            "# MAAT Quantum Validator\n\n"
            + "\n\n".join("**" + k + "**\n\n    " + s for k, s in records)
            + "\n"
        ).encode()
    if fmt == "tex":
        # No raw user control sequences, including a verbatim terminator.
        lines = [
            r"\documentclass{article}",
            r"\usepackage[margin=16mm]{geometry}",
            r"\begin{document}",
            r"\section*{MAAT Quantum Validator}",
            r"\footnotesize\begin{verbatim}",
        ]
        for k, s in records:
            lines += textwrap.wrap(
                k
                + " | "
                + ascii_math(s).replace("\\", "[backslash]").replace("^", "[caret]"),
                92,
            ) + [""]
        return "\n".join(lines + [r"\end{verbatim}", r"\end{document}"]).encode()
    raise ValueError("Unknown format")
