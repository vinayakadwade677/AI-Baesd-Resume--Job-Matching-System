import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

# Load the English NLP model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Downloading language model for the spacy POS tagger")
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

def preprocess_text(text):
    """
    Clean and preprocess the text.
    - Remove non-alphabetic characters
    - Convert to lowercase
    - Lemmatize and remove stop words
    """
    if not text:
        return ""
    
    # Remove special characters and digits
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    
    # Process text with spacy
    doc = nlp(text.lower())
    
    # Extract lemmas ignoring stop words and punctuation
    tokens = [token.lemma_ for token in doc if not token.is_stop and not token.is_punct and token.lemma_.strip()]
    
    return " ".join(tokens)

def extract_keywords(text):
    """
    Extract key skills/noun chunks from text.
    """
    if not text:
        return set()
        
    doc = nlp(text)
    keywords = set()
    
    # Extract noun chunks (often represent skills like "Machine Learning", "Python")
    for chunk in doc.noun_chunks:
        clean_chunk = chunk.text.strip().lower()
        if len(clean_chunk) > 2 and not clean_chunk.isnumeric():
            # Remove common stop words from start of chunk
            clean_chunk = re.sub(r'^(a|an|the|this|that|these|those|some|any|my|your|his|her|its|our|their|every|all|many|much|few)\s+', '', clean_chunk)
            clean_chunk = re.sub(r'[^a-z0-9\+\-\#\s]', '', clean_chunk).strip()
            
            # Additional generic word filtering
            generic_words = {'experience', 'knowledge', 'ability', 'years', 'team', 'work', 'skills', 'degree', 'understanding', 'candidate', 'developer', 'engineer', 'role'}
            if clean_chunk and len(clean_chunk) > 2 and clean_chunk not in generic_words:
                keywords.add(clean_chunk)
                
    # Also extract proper nouns and entities which might be specific technologies
    for ent in doc.ents:
        if ent.label_ in ['ORG', 'PRODUCT', 'GPE']:
            clean_ent = ent.text.lower().strip()
            clean_ent = re.sub(r'[^a-z0-9\+\-\#\s]', '', clean_ent).strip()
            if len(clean_ent) > 2:
                keywords.add(clean_ent)
                
    return keywords

def calculate_similarity(job_desc, resumes):
    """
    Calculate the cosine similarity between the job description and a list of resumes.
    job_desc: str
    resumes: list of dicts [{'id': 1, 'content': '...'}, ...]
    
    Returns a list of tuples (resume_id, score)
    """
    if not resumes:
        return []

    # Preprocess job description
    clean_job_desc = preprocess_text(job_desc)
    
    # Preprocess all resumes
    clean_resumes = [preprocess_text(r['content']) for r in resumes]
    resume_ids = [r['id'] for r in resumes]
    
    # Combine job desc and resumes for vectorization
    documents = [clean_job_desc] + clean_resumes
    
    # Vectorize
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(documents)
    
    # Calculate cosine similarity of the job desc (index 0) against all resumes
    similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
    
    # Extract keywords from the job description
    job_keywords = extract_keywords(job_desc)
    
    # Create the result list
    results = []
    for i, score in enumerate(similarities):
        # Convert numpy float to standard python float and round it to 2 decimal places
        final_score = round(float(score) * 100, 2)
        
        # Extract keywords from the resume
        resume_content = resumes[i]['content']
        resume_keywords = extract_keywords(resume_content)
        
        # Calculate matched and missing
        matched = list(job_keywords.intersection(resume_keywords))
        missing = list(job_keywords.difference(resume_keywords))
        
        # Sort for consistency
        matched.sort()
        missing.sort()
        
        results.append({
            'resume_id': resume_ids[i],
            'score': final_score,
            'matched_keywords': matched[:12], # limit to 12
            'missing_keywords': missing[:15]  # limit to 15
        })
        
    # Sort by score descending
    results.sort(key=lambda x: x['score'], reverse=True)
    
    return results
