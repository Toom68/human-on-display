"""A4 Print-Friendly LEGO-Style CSS for HUMAN ON DISPLAY Assembly Booklet."""

CSS = """
@page {
  size: A4 portrait;
  margin: 15mm 13mm 15mm 13mm;
  @top-left {
    content: "HUMAN ON DISPLAY — ASSEMBLY BOOKLET";
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7.5pt;
    font-weight: bold;
    color: #475569;
    letter-spacing: 0.4px;
    border-bottom: 0.6pt solid #cbd5e1;
    padding-bottom: 2mm;
  }
  @top-right {
    content: string(chapter-title);
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7.5pt;
    color: #475569;
    white-space: nowrap;
    border-bottom: 0.6pt solid #cbd5e1;
    padding-bottom: 2mm;
  }
  @bottom-left {
    content: "Beginner Build Manual · Metric / AUD · Bambu Lab A1 Mini · Ink-Efficient A4";
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7pt;
    color: #64748b;
    border-top: 0.6pt solid #cbd5e1;
    padding-top: 2mm;
  }
  @bottom-right {
    content: "Page " counter(page) " of " counter(pages);
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 7.5pt;
    font-weight: bold;
    color: #334155;
    border-top: 0.6pt solid #cbd5e1;
    padding-top: 2mm;
  }
}

@page :first {
  margin: 12mm 13mm 12mm 13mm;
  @top-left { content: none; border: none; }
  @top-right { content: none; border: none; }
  @bottom-left { content: none; border: none; }
  @bottom-right { content: none; border: none; }
}

* {
  box-sizing: border-box;
}

body {
  font-family: "DejaVu Sans", Arial, Helvetica, sans-serif;
  font-size: 9.2pt;
  line-height: 1.42;
  color: #1e293b;
  background: #ffffff;
  margin: 0;
  padding: 0;
}

/* Cover / Welcome Page */
.cover-band {
  border: 2pt solid #1e293b;
  border-radius: 5px;
  padding: 10mm 8mm 8mm 8mm;
  margin-bottom: 6mm;
  background: #ffffff;
}
.cover-kicker {
  font-size: 8.5pt;
  font-weight: bold;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  color: #64748b;
  margin-bottom: 2mm;
}
.cover-title {
  font-size: 24pt;
  font-weight: bold;
  color: #0f172a;
  line-height: 1.1;
  margin: 0 0 2.5mm 0;
}
.cover-subtitle {
  font-size: 11.5pt;
  color: #334155;
  margin: 0 0 4mm 0;
}
.meta-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-top: 3mm;
}
.pill {
  display: inline-block;
  border: 1pt solid #334155;
  border-radius: 3px;
  padding: 1.5px 6px;
  font-size: 7.8pt;
  font-weight: bold;
  color: #1e293b;
  background: #f8fafc;
}
.pill-warn {
  border-color: #b45309;
  color: #92400e;
  background: #fffbeb;
}
.pill-danger {
  border-color: #991b1b;
  color: #991b1b;
  background: #fef2f2;
}
.pill-ok {
  border-color: #15803d;
  color: #166534;
  background: #f0fdf4;
}

/* Chapter Headers */
.chapter {
  page-break-before: always;
}
.chapter.first-chapter {
  page-break-before: auto;
}
.ch-header {
  border-left: 5pt solid #1e293b;
  border-bottom: 1.2pt solid #cbd5e1;
  padding: 2mm 0 2.5mm 4mm;
  margin-bottom: 4.5mm;
}
.ch-header h1 {
  string-set: chapter-title content();
  font-size: 15.5pt;
  font-weight: bold;
  color: #0f172a;
  margin: 0;
  line-height: 1.2;
}
.ch-num {
  font-size: 8.5pt;
  font-weight: bold;
  text-transform: uppercase;
  letter-spacing: 1px;
  color: #475569;
  margin-bottom: 1mm;
}
.ch-lead {
  font-size: 9.2pt;
  color: #334155;
  margin: 1.5mm 0 0 0;
}

h2 {
  font-size: 11.5pt;
  font-weight: bold;
  color: #0f172a;
  margin: 4.5mm 0 2mm 0;
  border-bottom: 0.6pt solid #e2e8f0;
  padding-bottom: 1mm;
  page-break-after: avoid;
}
h3 {
  font-size: 9.8pt;
  font-weight: bold;
  color: #1e293b;
  margin: 3mm 0 1.2mm 0;
  page-break-after: avoid;
}
p {
  margin: 0 0 2.5mm 0;
}
ul, ol {
  margin: 1mm 0 2.5mm 0;
  padding-left: 5.5mm;
}
li {
  margin-bottom: 1mm;
}
code {
  font-family: "DejaVu Sans Mono", monospace;
  font-size: 8.1pt;
  background: #f1f5f9;
  padding: 0.5px 3px;
  border-radius: 2px;
  color: #0f172a;
}

/* LEGO Step Cards */
.step-card {
  border: 1.1pt solid #94a3b8;
  border-radius: 4px;
  margin-bottom: 3.8mm;
  background: #ffffff;
  break-inside: avoid;
  page-break-inside: avoid;
}
.step-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #f8fafc;
  border-bottom: 0.8pt solid #cbd5e1;
  padding: 1.8mm 3mm;
}
.step-title-wrap {
  display: flex;
  align-items: center;
  gap: 6px;
}
.step-badge {
  display: inline-block;
  flex-shrink: 0;
  background: #1e293b;
  color: #ffffff;
  font-weight: bold;
  font-size: 8.2pt;
  padding: 1.5px 6px;
  border-radius: 3px;
  letter-spacing: 0.3px;
}
.step-title {
  font-size: 10pt;
  font-weight: bold;
  color: #0f172a;
}
.step-right {
  display: flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
}
.untested-tag {
  display: inline-block;
  border: 0.9pt solid #b45309;
  background: #fffbeb;
  color: #92400e;
  font-size: 7.2pt;
  font-weight: bold;
  padding: 1px 5px;
  border-radius: 3px;
}
.check-box {
  display: inline-block;
  flex-shrink: 0;
  width: 12px;
  height: 12px;
  border: 1.2pt solid #1e293b;
  border-radius: 2px;
  background: #ffffff;
  vertical-align: middle;
}
.parts-strip {
  background: #ffffff;
  border-bottom: 0.8pt dashed #cbd5e1;
  padding: 1.5mm 3mm;
  font-size: 8.1pt;
  color: #334155;
}
.parts-label {
  font-weight: bold;
  color: #0f172a;
  text-transform: uppercase;
  font-size: 7.4pt;
  letter-spacing: 0.4px;
  margin-right: 4px;
}
.step-body {
  padding: 2mm 3mm 2mm 3mm;
}
.step-body ol, .step-body ul {
  margin: 0.5mm 0 1mm 0;
}

/* Callout Boxes */
.box {
  border: 1pt solid #64748b;
  border-left: 4pt solid #334155;
  border-radius: 3px;
  padding: 2.2mm 3.2mm;
  margin: 2.5mm 0 3.2mm 0;
  background: #f8fafc;
  break-inside: avoid;
}
.box-warn {
  border-color: #d97706;
  border-left-color: #b45309;
  background: #fffbeb;
}
.box-danger {
  border-color: #dc2626;
  border-left-color: #991b1b;
  background: #fef2f2;
}
.box-gate {
  border-color: #0284c7;
  border-left-color: #0369a1;
  background: #f0f9ff;
}
.box-title {
  font-weight: bold;
  font-size: 8.8pt;
  margin-bottom: 1mm;
  color: #0f172a;
}
.box-danger .box-title { color: #991b1b; }
.box-warn .box-title { color: #92400e; }
.box-gate .box-title { color: #0369a1; }

/* Tables */
table {
  width: 100%;
  border-collapse: collapse;
  margin: 2mm 0 3.5mm 0;
  font-size: 8pt;
}
th {
  background: #f1f5f9;
  color: #0f172a;
  font-weight: bold;
  text-align: left;
  padding: 1.6mm 2mm;
  border: 0.6pt solid #94a3b8;
}
td {
  padding: 1.4mm 2mm;
  border: 0.5pt solid #cbd5e1;
  vertical-align: top;
}
tr:nth-child(even) td {
  background: #fafafa;
}
.num {
  text-align: right;
  white-space: nowrap;
}
.compact-table {
  font-size: 7.3pt;
}
.compact-table th, .compact-table td {
  padding: 1mm 1.5mm;
}

/* Figures & Diagrams */
.fig {
  border: 0.8pt solid #cbd5e1;
  border-radius: 4px;
  padding: 2mm;
  margin: 2.5mm 0 3.5mm 0;
  background: #ffffff;
  text-align: center;
  break-inside: avoid;
}
.fig img {
  max-width: 100%;
  max-height: 112mm;
  height: auto;
  display: block;
  margin: 0 auto;
}
.fig-tall img {
  max-height: 130mm;
}
.fig-grid {
  display: flex;
  gap: 3mm;
  justify-content: space-between;
  margin: 2.5mm 0 3.5mm 0;
  break-inside: avoid;
}
.fig-grid .fig {
  flex: 1;
  margin: 0;
}
.fig-grid .fig img {
  max-height: 58mm;
}
.fig-cap {
  font-size: 7.8pt;
  color: #475569;
  margin-top: 1.5mm;
  text-align: left;
}

/* Checklists */
.checklist {
  list-style: none;
  padding-left: 0;
}
.checklist li {
  margin-bottom: 1.5mm;
  padding-left: 5mm;
  text-indent: -5mm;
}
.two-col {
  display: flex;
  gap: 4mm;
}
.two-col > div {
  flex: 1;
}
.small {
  font-size: 8pt;
  color: #475569;
}
"""
