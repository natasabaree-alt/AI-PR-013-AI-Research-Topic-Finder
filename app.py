import os, json, re
from collections import Counter
from flask import Flask, request, render_template, Response
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

app = Flask(__name__)
BASE = os.path.dirname(os.path.abspath(__file__))

STOPWORDS = {
    "the","and","for","in","of","to","a","an","is","are","on","with","using","used",
    "from","by","this","that","systems","system","applications","application","models",
    "model","learning","analysis","based","data","research","ai","into","across"
}

class ResearchTopicFinder:
    def __init__(self, papers_path):
        with open(papers_path, "r", encoding="utf-8-sig") as f:
            self.papers = json.load(f)
        self.topic_clusters = {}
        self.process_papers()
        self.cluster_topics(n_clusters=4)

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

    def find_trending_topics(self, domain=None):
        papers = self.papers
        if domain:
            papers = [p for p in papers if p.get("domain", "").lower() == domain.lower()]
        all_kw = []
        for p in papers:
            all_kw.extend(p.get("keywords", []))
        return {
            "trending_keywords": Counter(all_kw).most_common(10),
            "total_papers": len(papers),
        }

    def cluster_topics(self, n_clusters=4):
        n_clusters = max(2, min(n_clusters, len(self.papers)))
        abstracts = [p["clean_text"] for p in self.papers]
        vectorizer = TfidfVectorizer(max_features=100)
        vectors = vectorizer.fit_transform(abstracts)
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(vectors)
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

finder = ResearchTopicFinder(os.path.join(BASE, "research_papers.json"))
clusters = finder.topic_clusters

@app.route("/", methods=["GET", "POST"])
def index():
    interests = request.form.get("interests", "healthcare nlp transformers").strip() if request.method == "POST" else "healthcare nlp transformers"
    domain = request.form.get("domain", "All").strip() if request.method == "POST" else "All"
    domains = ["All"] + sorted(set(p["domain"] for p in finder.papers))
    papers = finder.papers if domain == "All" else [p for p in finder.papers if p["domain"] == domain]
    recs = finder.get_topic_recommendations(interests, n=5)
    trends = finder.find_trending_topics(None if domain == "All" else domain)
    return render_template("index.html", interests=interests, domain=domain, domains=domains,
                           papers=papers, recs=recs, trends=trends, clusters=clusters)

@app.route("/download/report")
def download_report():
    q = request.args.get("interests", "healthcare nlp transformers")
    txt = finder.generate_report(q)
    return Response(txt, mimetype="text/plain", headers={"Content-Disposition": "attachment; filename=topic_finder_report.txt"})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
