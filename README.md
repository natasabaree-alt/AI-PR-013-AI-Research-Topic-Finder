# AI-PR-013: AI Research Topic Finder

- **Student Name:** Sabareeswaran N
- **Student Code:** DAS018459
- **Internship ID:** 8616
- **Task ID:** AI-PR-013
- **Organization:** Data Alcott Systems (https://www.freeinternships.in/)
- **Tech Stack:** Python, NLP, Scikit-learn (TF-IDF, KMeans), Flask, Matplotlib

## Project Overview
The AI Research Topic Finder analyzes a curated corpus of 15 research papers across multiple domains to extract keywords, detect trending topics, cluster related papers using TF-IDF vectorization and KMeans clustering, generate personalized topic recommendations, and export formatted TXT reports via a Flask web interface.

## Setup and How to Run
1. Install dependencies: pip install -r Source_Code/requirements.txt
2. Run NLP pipeline and generate charts: python Source_Code/train_013.py
3. Run Flask web app: python Source_Code/app.py (open http://127.0.0.1:5000)
4. Generate DOCX report: python Source_Code/build_report_013.py

## Features
- 15 curated research papers stored in Source_Code/research_papers.json
- NLP text preprocessing and stopword filtering
- Keyword extraction and trending topic frequency analysis
- Topic clustering using TF-IDF and KMeans (k=4)
- Domain filtering and personalized recommendations based on user interests
- Downloadable TXT report export and 18-section DOCX report