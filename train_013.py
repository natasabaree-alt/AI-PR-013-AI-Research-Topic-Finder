import json, os, re, joblib
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

BASE   = r"C:\Users\acer\OneDrive\Desktop\AI_PR_013"
SRC    = os.path.join(BASE, "Source_Code")
CHARTS = os.path.join(BASE, "Charts_for_Report")
os.makedirs(CHARTS, exist_ok=True)

STOPWORDS = {
    "the","and","for","in","of","to","a","an","is","are","on","with","using","used",
    "from","by","this","that","systems","system","applications","application","models",
    "model","learning","analysis","based","data","research","ai","into","across"
}

class ResearchTopicFinder:
    def __init__(self, papers_path):
        with open(papers_path, "r", encoding="utf-8") as f:
            self.papers = json.load(f)
        self.topics = {}
        self.topic_clusters = {}
        self.vectorizer = None
        self.kmeans = None
        self.process_papers()

    def preprocess_text(self, text):
        text = str(text).lower()
        text = re.sub(r"[^a-z0-9\s-]", " ", text)
        tokens = [t for t in text.split() if t not in STOPWORDS and len(t) > 2]
        return " ".join(tokens)

    def extract_keywords(self, text, n=5):
        words = text.split()
        freq = Counter(words)
        return [w for w, _ in freq.most_common(n)]

    def process_papers(self):
        for p in self.papers:
            p["clean_text"] = self.preprocess_text(p.get("title", "") + " " + p.get("abstract", ""))
            p["keywords"] = self.extract_keywords(p["clean_text"], n=5)
        return self.papers

    def find_trending_topics(self, domain=None):
        papers = self.papers
        if domain:
            papers = [p for p in papers if p.get("domain", "").lower() == domain.lower()]
        all_kw = []
        domain_trends = {}
        for p in papers:
            d = p.get("domain", "General")
            all_kw.extend(p.get("keywords", []))
            domain_trends.setdefault(d, []).extend(p.get("keywords", []))
        trending = Counter(all_kw).most_common(10)
        return {
            "trending_keywords": trending,
            "domain_trends": {d: Counter(kw).most_common(5) for d, kw in domain_trends.items()},
            "total_papers": len(papers),
        }

    def cluster_topics(self, n_clusters=4):
        n_clusters = max(2, min(n_clusters, len(self.papers)))
        abstracts = [p["clean_text"] for p in self.papers]
        self.vectorizer = TfidfVectorizer(max_features=100)
        vectors = self.vectorizer.fit_transform(abstracts)
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = self.kmeans.fit_predict(vectors)
        self.topic_clusters = {}
        for i, cid in enumerate(clusters):
            self.topic_clusters.setdefault(int(cid), []).append(self.papers[i])
        return self.topic_clusters

    def get_topic_recommendations(self, interests, n=5):
        clean_q = self.preprocess_text(interests)
        q_kw = set(self.extract_keywords(clean_q, n=10))
        scored = []
        for p in self.papers:
            score = sum(1 for k in q_kw if k in p["clean_text"])
            if score > 0:
                scored.append({
                    "title": p["title"],
                    "domain": p["domain"],
                    "year": p.get("year", ""),
                    "keywords": p["keywords"],
                    "match_score": score,
                })
        scored.sort(key=lambda x: x["match_score"], reverse=True)
        return scored[:n]

    def get_domain_summary(self):
        counts = Counter(p.get("domain", "General") for p in self.papers)
        lines = ["Research Domain Summary", "=" * 50]
        for d, c in counts.most_common():
            lines.append(f"{d}: {c} papers")
        lines.append(f"Total Papers: {len(self.papers)}")
        return "\n".join(lines)

    def generate_report(self, interests=None):
        trends = self.find_trending_topics()
        domains = sorted(set(p.get("domain", "General") for p in self.papers))
        out = [
            "Research Topic Finder Report",
            "=" * 60,
            f"Total Papers: {len(self.papers)}",
            f"Domains: {', '.join(domains)}",
            "",
            "Trending Topics:",
        ]
        for kw, cnt in trends["trending_keywords"]:
            out.append(f" - {kw}: {cnt} mentions")
        if interests:
            out.append(f"\nPersonalized Recommendations for: {interests}")
            for i, rec in enumerate(self.get_topic_recommendations(interests), 1):
                out.append(f"{i}. {rec['title']} | Domain: {rec['domain']} | Score: {rec['match_score']}")
        return "\n".join(out)

finder = ResearchTopicFinder(os.path.join(SRC, "research_papers.json"))
clusters = finder.cluster_topics(n_clusters=4)
trends = finder.find_trending_topics()

# Chart 1: Domain Distribution
dom_counts = Counter(p["domain"] for p in finder.papers)
plt.figure(figsize=(8, 4.5))
plt.barh(list(dom_counts.keys())[::-1], list(dom_counts.values())[::-1], color="#0f3d7c")
plt.title("Papers per Domain"); plt.tight_layout()
plt.savefig(os.path.join(CHARTS, "01_domain_distribution.png"), dpi=160); plt.close()

# Chart 2: Top Keywords
kws, cnts = zip(*trends["trending_keywords"])
plt.figure(figsize=(8, 4.5))
plt.barh(list(kws)[::-1], list(cnts)[::-1], color="#1d4ed8")
plt.title("Top Trending Keywords"); plt.tight_layout()
plt.savefig(os.path.join(CHARTS, "02_trending_keywords.png"), dpi=160); plt.close()

# Chart 3: Cluster Sizes
c_keys = [f"Cluster {k}" for k in sorted(clusters.keys())]
c_vals = [len(clusters[k]) for k in sorted(clusters.keys())]
plt.figure(figsize=(6.5, 4))
plt.bar(c_keys, c_vals, color="#2563eb")
plt.title("KMeans Topic Cluster Sizes"); plt.tight_layout()
plt.savefig(os.path.join(CHARTS, "03_cluster_sizes.png"), dpi=160); plt.close()

# Chart 4: Year Trend
yr_counts = Counter(p.get("year", "N/A") for p in finder.papers)
yrs = sorted(yr_counts.keys())
plt.figure(figsize=(6.5, 4))
plt.plot(yrs, [yr_counts[y] for y in yrs], marker="o", color="#0f3d7c")
plt.title("Publications by Year"); plt.tight_layout()
plt.savefig(os.path.join(CHARTS, "04_year_trend.png"), dpi=160); plt.close()

joblib.dump({"finder": finder, "clusters": clusters, "trends": trends}, os.path.join(SRC, "finder_013.joblib"))
print("DONE AI-PR-013 PIPELINE! Papers:", len(finder.papers), "Clusters:", len(clusters))
