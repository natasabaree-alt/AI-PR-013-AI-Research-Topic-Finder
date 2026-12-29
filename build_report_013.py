import glob
import json
import os
import re
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE     = r"C:\Users\acer\OneDrive\Desktop\AI_PR_013"
SRC      = os.path.join(BASE, "Source_Code")
CHARTS   = os.path.join(BASE, "Charts_for_Report")
OUT_DOCX = os.path.join(BASE, "AI_PR_013_DAS018459_SABAREESWARAN_Report.docx")

papers_path = os.path.join(SRC, "research_papers.json")
with open(papers_path, "r", encoding="utf-8-sig") as f:
    papers = json.load(f)

STOPWORDS = {
    "the", "and", "for", "in", "of", "to", "a", "an", "is", "are", "on", "with",
    "using", "used", "from", "by", "this", "that", "systems", "system",
    "applications", "application", "models", "model", "learning", "analysis",
    "based", "data", "research", "ai", "into", "across"
}

def preprocess_text(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s-]", " ", text)
    tokens = [t for t in text.split() if t not in STOPWORDS and len(t) > 2]
    return " ".join(tokens)

all_kw = []
domain_counts = Counter()
year_counts = Counter()
enriched_papers = []
for p in papers:
    dom = p.get("domain", "General")
    yr = str(p.get("year", "N/A"))
    domain_counts[dom] += 1
    year_counts[yr] += 1
    cleaned = preprocess_text(p.get("title", "") + " " + p.get("abstract", ""))
    kw = [w for w, _ in Counter(cleaned.split()).most_common(5)]
    all_kw.extend(kw)
    enriched_papers.append({
        "title": p.get("title", ""),
        "domain": dom,
        "year": yr,
        "keywords": ", ".join(kw)
    })

trending_keywords = Counter(all_kw).most_common(12)

# Generate Architecture Flowchart for Section 9
arch_path = os.path.join(CHARTS, "00_system_architecture.png")
fig, ax = plt.subplots(figsize=(9.5, 3.2))
ax.set_xlim(0, 10)
ax.set_ylim(0, 3.5)
ax.axis("off")

boxes = [
    (0.2, 1.1, 1.65, 1.3, "JSON Corpus\n(15 Papers)"),
    (2.2, 1.1, 1.75, 1.3, "NLP Cleaning\n& Keywords"),
    (4.3, 1.1, 1.75, 1.3, "TF-IDF &\nKMeans (k=4)"),
    (6.4, 1.1, 1.65, 1.3, "Flask Web UI\n127.0.0.1:5000"),
    (8.4, 1.1, 1.4,  1.3, "TXT & DOCX\nReports"),
]
for x, y, w, h, label in boxes:
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.15",
                                  linewidth=1.5, edgecolor="#0F3D7C", facecolor="#EBF2FC")
    ax.add_patch(rect)
    ax.text(x + w/2, y + h/2, label, ha="center", va="center", fontsize=9.5, fontweight="bold", color="#0F3D7C")

for i in range(len(boxes) - 1):
    x1 = boxes[i][0] + boxes[i][2] + 0.08
    x2 = boxes[i+1][0] - 0.08
    ax.annotate("", xy=(x2, 1.75), xytext=(x1, 1.75),
                arrowprops=dict(arrowstyle="->", lw=2, color="#1D4ED8"))

ax.text(5.0, 3.05, "AI-PR-013 End-to-End Topic Discovery Architecture", ha="center", va="center", fontsize=11, fontweight="bold", color="#0F3D7C")
plt.tight_layout()
plt.savefig(arch_path, dpi=180)
plt.close()

def set_cell_bg(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def add_page_number_fields(run):
    for xml_frag in [
        f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>',
        f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>',
        f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>',
        f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>',
    ]:
        run._r.append(parse_xml(xml_frag))

doc = docx.Document()

for sec in doc.sections:
    sec.top_margin = Inches(0.85)
    sec.bottom_margin = Inches(0.85)
    sec.left_margin = Inches(0.9)
    sec.right_margin = Inches(0.9)
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = footer.add_run("Page ")
    r1.font.name = "Times New Roman"; r1.font.size = Pt(10)
    r2 = footer.add_run("")
    r2.font.name = "Times New Roman"; r2.font.size = Pt(10)
    add_page_number_fields(r2)
    r3 = footer.add_run("  |  AI-PR-013  |  DAS018459  |  Sabareeswaran N")
    r3.font.name = "Times New Roman"; r3.font.size = Pt(10)

normal_style = doc.styles["Normal"]
normal_style.font.name = "Times New Roman"
normal_style.font.size = Pt(12)
normal_style.paragraph_format.line_spacing = 1.5

def add_heading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(16)
    run.bold = True
    run.font.color.rgb = RGBColor(0x0F, 0x3D, 0x7C)

def add_sub(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(13)
    run.bold = True
    run.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)

def add_body(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)

def add_bullets(items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(item)
        r.font.name = "Times New Roman"; r.font.size = Pt(11.5)

def add_table(headers, rows, caption):
    cap_p = doc.add_paragraph()
    cap_p.paragraph_format.space_before = Pt(6)
    cap_p.paragraph_format.space_after = Pt(3)
    cap_r = cap_p.add_run(caption)
    cap_r.bold = True; cap_r.font.name = "Times New Roman"; cap_r.font.size = Pt(10.5)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        set_cell_bg(cell, "0F3D7C")
        r = cell.paragraphs[0].add_run(str(h))
        r.bold = True; r.font.name = "Times New Roman"; r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            r = table.rows[i + 1].cells[j].paragraphs[0].add_run(str(val))
            r.font.name = "Times New Roman"; r.font.size = Pt(9.5)
    doc.add_paragraph()

def add_img(path, caption, width=5.8):
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(path, width=Inches(width))
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(caption); r.italic = True; r.font.name = "Times New Roman"; r.font.size = Pt(10)

# 1. Title Page
add_heading("1. Title Page")
add_body("Internship Project Report on AI Research Topic Finder Using Natural Language Processing, TF-IDF Vectorization, KMeans Clustering, and Flask Web Deployment.")
add_table(
    ["Attribute", "Specification"],
    [
        ["Project / Task ID", "AI-PR-013"],
        ["Task Title", "AI Research Topic Finder"],
        ["Student Name", "Sabareeswaran N"],
        ["Student Code / ID", "DAS018459"],
        ["Domain", "Artificial Intelligence & Data Science (NLP & Topic Discovery)"],
        ["Internship Provider", "Data Alcott Systems (https://www.freeinternships.in/)"],
        ["Dataset Size", f"{len(papers)} Curated Research Papers ({len(domain_counts)} Domains)"],
        ["Deployment Stack", "Python, Scikit-learn, Flask, Matplotlib, python-docx"],
    ],
    "Table 1.1: Internship Project Metadata and Submission Details"
)
add_body("This document provides complete technical documentation for the AI-PR-013 deliverable, covering dataset ingestion, text preprocessing, keyword frequency scoring, unsupervised clustering, personalized interest matching, web dashboard operations, visual analytics, and future extensions.")
doc.add_page_break()

# 2. Declaration and Acknowledgement
add_heading("2. Declaration and Acknowledgement")
add_sub("Declaration")
add_body("I, Sabareeswaran N (Student Code: DAS018459), hereby declare that the project work entitled 'AI Research Topic Finder' under Task ID AI-PR-013 has been carried out by me for the AI & Data Science internship with Data Alcott Systems. All source code, experiments, visualizations, and documentation presented in this report represent verified execution outputs from my local development environment.")
add_sub("Acknowledgement")
add_body("I express my sincere gratitude to the mentorship and evaluation team at Data Alcott Systems (FreeInternships.in) for providing structured task specifications, clear evaluation checklists, and practical exposure to end-to-end NLP workflows. I also thank my peers and academic environment for supporting iterative testing, UI validation, and documentation quality assurance.")
doc.add_page_break()

# 3. Abstract
add_heading("3. Abstract")
add_body("Academic publishing across artificial intelligence, healthcare informatics, robotics, ethics, and systems engineering expands at a pace that makes manual literature discovery slow and fragmented. Researchers and undergraduate students frequently struggle to identify emerging sub-topics, compare domain coverage, and map personal interests to relevant publications.")
add_body("This report presents the design, implementation, and validation of the AI Research Topic Finder (AI-PR-013). The system ingests a structured JSON corpus of 15 research papers across 12 domains, performs deterministic text normalization and stopword filtering, extracts top keywords per paper, computes global and domain-level trend frequencies, and applies TF-IDF vectorization followed by KMeans clustering (k=4).")
add_body("To make discovery interactive, the pipeline is integrated into a Flask web application hosted at 127.0.0.1:5000. Users can filter papers by domain, enter interest queries for ranked topic recommendations, inspect trending keywords, and export formatted TXT reports. Verification confirmed zero-error execution, reproducible charts, and complete alignment with task submission criteria.")
doc.add_page_break()

# 4. Table of Contents
add_heading("4. Table of Contents")
toc_rows = [
    ["1", "Title Page", "Metadata, task scope, student credentials"],
    ["2", "Declaration and Acknowledgement", "Authenticity statement and credits"],
    ["3", "Abstract", "Executive summary of NLP & Flask solution"],
    ["4", "Table of Contents", "Section index and coverage"],
    ["5", "List of Abbreviations, Figures, and Tables", "Terminology and visual inventory"],
    ["6", "Introduction", "Context and motivation for automated discovery"],
    ["7", "Problem Statement", "Limitations of manual literature screening"],
    ["8", "Existing System", "Baseline tools and operational gaps"],
    ["9", "Proposed System", "Architecture, flowchart, and modules"],
    ["10", "Objectives", "Technical and functional targets"],
    ["11", "Scope of Work", "Deliverables, boundaries, and assumptions"],
    ["12", "Literature Survey", "Vector space models and clustering foundations"],
    ["13", "Methodology", "Preprocessing, TF-IDF, KMeans, and ranking"],
    ["14", "Results and Discussion", "Metrics, tables, charts, and UI walkthrough"],
    ["15", "Conclusion", "Summary of verified outcomes"],
    ["16", "Future Scope", "API ingestion, embeddings, and evaluation"],
    ["17", "References", "Libraries, standards, and portal sources"],
    ["18", "Dataset Link", "Corpus path and reference URLs"],
]
add_table(["Sec.", "Section Title", "Primary Contents"], toc_rows, "Table 4.1: Complete Report Structure")
doc.add_page_break()

# 5. List of Abbreviations, Figures, and Tables
add_heading("5. List of Abbreviations, Figures, and Tables")
add_table(
    ["Abbreviation", "Full Form"],
    [
        ["AI / ML", "Artificial Intelligence / Machine Learning"],
        ["NLP", "Natural Language Processing"],
        ["TF-IDF", "Term Frequency - Inverse Document Frequency"],
        ["JSON", "JavaScript Object Notation"],
        ["UI / UX", "User Interface / User Experience"],
        ["CSV / TXT / DOCX", "Comma-Separated Values / Plain Text / Word Document"],
    ],
    "Table 5.1: Abbreviations Used in Report"
)
add_sub("Figures and Tables Included")
add_bullets([
    "Table 1.1: Internship Project Metadata and Submission Details",
    "Table 4.1: Complete Report Structure",
    "Figure 9.1: AI-PR-013 End-to-End Topic Discovery Architecture",
    "Table 13.1: Curated Research Papers Corpus Summary",
    "Table 14.1: Top Trending Keywords Across Corpus",
    "Table 14.2: Domain-Wise Publication Distribution",
    "Figures 14.1–14.4: EDA, Keyword, Cluster, and Year Trend Visualizations",
])
doc.add_page_break()

# 6. Introduction
add_heading("6. Introduction")
add_body("Modern AI research spans foundational model architectures, multimodal healthcare diagnostics, autonomous robotics, privacy-preserving federated learning, quantum-assisted optimization, and trustworthy AI governance. While open repositories host millions of preprints, newcomers often lack a structured entry point to understand how sub-fields relate.")
add_body("Automated topic discovery bridges raw bibliographic text and actionable study plans. By combining lexical normalization, term-weighting, clustering, and interactive filtering, a lightweight research assistant can summarize an entire corpus in seconds.")
add_body("In Task AI-PR-013, the objective was to build a self-contained, reproducible Python application without heavy external database dependencies, ensuring portability across student laptops and fast local demonstrations.")
doc.add_page_break()

# 7. Problem Statement
add_heading("7. Problem Statement")
add_body("Researchers and internship candidates reviewing multi-domain paper lists face three recurring bottlenecks: high reading overhead across abstracts, inconsistent terminology across disciplines, and difficulty prioritizing topics aligned with personal career goals.")
add_body("Static keyword searches often miss broader thematic groupings, while complex neural topic models can introduce heavy GPU requirements and opaque outputs during short evaluations. Therefore, a transparent, deterministic NLP pipeline with clear visual diagnostics and exportable summaries is required.")
doc.add_page_break()

# 8. Existing System
add_heading("8. Existing System")
add_body("Traditional literature tracking relies on browser bookmarks, ad-hoc spreadsheets, or manual CTRL+F searches inside PDFs. Although familiar, these approaches scale poorly as corpus size grows and offer no automated grouping of semantically related abstracts.")
add_bullets([
    "No automated removal of boilerplate academic terms or punctuation noise.",
    "Lack of quantitative keyword frequency rankings across domains.",
    "Absence of cluster-level overviews to spot overlapping or under-represented areas.",
    "Manual copy-pasting required to compile briefing notes or project proposals.",
])
doc.add_page_break()

# 9. Proposed System
add_heading("9. Proposed System")
add_body("The proposed AI Research Topic Finder implements a modular pipeline where data loading, NLP preprocessing, clustering, web serving, and report generation are cleanly separated. A UTF-8 JSON file stores paper metadata without requiring a relational database server.")
add_img(arch_path, "Figure 9.1: AI-PR-013 End-to-End Topic Discovery Architecture", width=6.2)
add_bullets([
    "Data Layer: research_papers.json containing titles, abstracts, domains, and publication years.",
    "NLP Engine: lowercase normalization, regex punctuation stripping, stopword removal, and Counter-based keyword extraction.",
    "Clustering Module: TfidfVectorizer (max_features=100) paired with KMeans (n_clusters=4, random_state=42).",
    "Presentation Layer: Flask application at 127.0.0.1:5000 with domain filtering, interest scoring, and TXT report download.",
])
doc.add_page_break()

# 10. Objectives
add_heading("10. Objectives")
add_body("The project was structured around measurable engineering objectives aligned with the 7-day Data Alcott Systems timeline:")
add_bullets([
    "Construct a validated 15-paper JSON corpus covering diverse AI and computing domains.",
    "Implement deterministic text preprocessing and top-N keyword extraction per publication.",
    "Compute corpus-wide and domain-specific trending keywords alongside yearly publication counts.",
    "Cluster research abstracts using TF-IDF and KMeans to expose thematic groupings.",
    "Deliver personalized recommendations based on user-supplied interest phrases.",
    "Provide a responsive Flask dashboard and automated DOCX/TXT report artifacts.",
])
doc.add_page_break()

# 11. Scope of Work
add_heading("11. Scope of Work")
add_body("The scope encompasses local Python execution on Windows PowerShell, offline reproducibility without external API keys, visual chart generation, Flask-based interactive querying, and formal documentation.")
add_body("Out-of-scope items for this iteration include multi-user authentication, cloud database persistence, real-time scraping of paywalled journals, and large-language-model fine-tuning. These items are documented as future enhancements in Section 16.")
doc.add_page_break()

# 12. Literature Survey
add_heading("12. Literature Survey")
add_body("Information retrieval and topic discovery have long relied on statistical term-weighting schemes such as TF-IDF to measure token salience relative to a document collection. When combined with centroid-based clustering algorithms like KMeans, TF-IDF provides fast, interpretable grouping for short technical abstracts.")
add_body("Recent literature also explores probabilistic topic models (LDA) and dense transformer embeddings (SBERT, BERTopic). However, for small-to-medium curated catalogs and educational benchmarks, lightweight lexical-plus-TF-IDF pipelines remain attractive due to low memory footprint, deterministic seeds, and straightforward auditability.")
doc.add_page_break()

# 13. Methodology
add_heading("13. Methodology")
add_body("Step 1 (Corpus Preparation): Papers are loaded from research_papers.json using utf-8-sig decoding to prevent BOM parsing failures during cross-platform edits.")
add_body("Step 2 (Preprocessing & Keywords): Combined title and abstract strings are lowercased, stripped of non-alphanumeric characters, filtered against domain stopwords and token length > 2, and ranked via Counter to retain the top 5 keywords per paper.")
add_body("Step 3 (Clustering & Ranking): Cleaned texts are transformed via TfidfVectorizer and grouped into 4 clusters via KMeans. Interest queries undergo the same preprocessing and are scored by token overlap against each paper's cleaned text.")
paper_rows = [[str(i), p["title"][:42], p["domain"], p["year"], p["keywords"][:32]] for i, p in enumerate(enriched_papers, 1)]
add_table(["#", "Title", "Domain", "Year", "Top Keywords"], paper_rows, "Table 13.1: Curated Research Papers Corpus Summary")
doc.add_page_break()

# 14. Results and Discussion
add_heading("14. Results and Discussion")
add_body("Executing the NLP pipeline across all 15 papers succeeded with zero runtime errors. Domain coverage spans Healthcare, AI Ethics, Generative AI, Robotics, Privacy, Computer Vision, Social Networks, Environment, Quantum, NLP, Automotive, and IoT.")
add_table(
    ["Rank", "Keyword", "Mentions"],
    [[str(i), k, str(v)] for i, (k, v) in enumerate(trending_keywords, 1)],
    "Table 14.1: Top Trending Keywords Across Corpus"
)
add_table(
    ["Domain", "Paper Count"],
    [[d, str(c)] for d, c in domain_counts.most_common()],
    "Table 14.2: Domain-Wise Publication Distribution"
)
add_body("During Flask verification at 127.0.0.1:5000, switching from joblib-serialized class instances to direct JSON-backed initialization eliminated pickle __main__ attribute errors. Domain filtering, interest-based recommendation queries, and TXT report downloads all functioned reliably.")

chart_files = [p for p in sorted(glob.glob(os.path.join(CHARTS, "*.png"))) if not p.endswith("00_system_architecture.png")]
for idx, img_path in enumerate(chart_files, 1):
    add_img(img_path, f"Figure 14.{idx}: {os.path.basename(img_path)}", width=5.7)
doc.add_page_break()

# 15. Conclusion
add_heading("15. Conclusion")
add_body("Task AI-PR-013 (AI Research Topic Finder) was successfully implemented, debugged, and verified for Student Code DAS018459. The solution satisfies core NLP extraction, clustering, visualization, web interaction, and reporting requirements.")
add_body("Key engineering takeaways include handling UTF-8 BOM encodings explicitly, avoiding fragile class-level pickle coupling across scripts, and pairing quantitative charts with clear written interpretation.")
doc.add_page_break()

# 16. Future Scope
add_heading("16. Future Scope")
add_bullets([
    "Integrate arXiv, Crossref, and Semantic Scholar APIs for live bibliographic ingestion.",
    "Add transformer embeddings and cosine-similarity semantic search alongside lexical matching.",
    "Compute silhouette scores and topic coherence metrics to tune cluster count dynamically.",
    "Export styled PDF/DOCX executive briefs directly from Flask endpoints.",
])
doc.add_page_break()

# 17. References
add_heading("17. References")
add_bullets([
    "Scikit-learn Developers: TfidfVectorizer and KMeans Documentation — https://scikit-learn.org/",
    "Pallets Projects: Flask Web Framework Documentation — https://flask.palletsprojects.com/",
    "Hunter, J. D.: Matplotlib: A 2D Graphics Environment — https://matplotlib.org/",
    "Python Software Foundation: python-docx Documentation — https://python-docx.readthedocs.io/",
    "Data Alcott Systems / FreeInternships.in: Task AI-PR-013 Specification — https://www.freeinternships.in/",
])
doc.add_page_break()

# 18. Dataset Link
add_heading("18. Dataset Link")
add_body("Primary Local Dataset: C:\\Users\\acer\\OneDrive\\Desktop\\AI_PR_013\\Source_Code\\research_papers.json (15 curated JSON records).")
add_body("Internship Portal Reference: https://www.freeinternships.in/ (Task AI-PR-013, Student Code: DAS018459).")
doc.save(OUT_DOCX)
print("SAVED FULL REPORT:", OUT_DOCX)