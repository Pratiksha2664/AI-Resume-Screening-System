import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def words(t): return set(re.findall(r"[a-zA-Z][a-zA-Z+#.]{1,30}", t.lower()))
def calculate_match(resume_text, required_skills):
    rw=words(resume_text); req=[s.strip().lower() for s in re.split(r"[,;/|]+",required_skills) if s.strip()]
    matched=[s for s in req if s in rw or s.replace(" ","") in resume_text.lower().replace(" ","")]
    missing=[s for s in req if s not in matched]; skill=(len(matched)/len(req)*100) if req else 0
    try:
        m=TfidfVectorizer(stop_words="english").fit_transform([resume_text,required_skills]); sim=float(cosine_similarity(m[0:1],m[1:2])[0][0])*100
    except Exception: sim=0
    return {"score":round(skill*.7+sim*.3),"matched":matched,"missing":missing}
