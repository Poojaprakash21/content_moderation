import sqlite3
import random
import string
from database import get_connection

CATEGORIES = [
    "abuse", "violence", "sexual", "hate", "scam", 
    "selfharm", "misinformation", "drugs", "harassment", 
    "profanity", "political_extremism"
]

SEVERITIES = ["low", "medium", "high"]

def generate_terms(count=50000):
    terms = []
    # Seed common ones for testing
    essential = [
        ("kill", "violence", "high"),
        ("die", "violence", "medium"),
        ("idiot", "abuse", "medium"),
        ("scam", "scam", "high"),
        ("free money", "scam", "medium"),
        ("buy now", "scam", "low"),
        ("hate", "hate", "medium"),
        ("toxic", "harassment", "medium"),
    ]
    for term, cat, sev in essential:
        terms.append((term, cat, sev, "en", 1))

    # Generate random terms to reach count
    for _ in range(count - len(essential)):
        # Random word-like string
        word_len = random.randint(4, 12)
        term = "".join(random.choices(string.ascii_lowercase, k=word_len))
        cat = random.choice(CATEGORIES)
        sev = random.choice(SEVERITIES)
        terms.append((term, cat, sev, "en", 1))
    
    return terms

def seed():
    print(f"Generating 50,000 terms...")
    terms = generate_terms(50000)
    
    conn = get_connection()
    cursor = conn.cursor()
    
    print("Seeding database...")
    # Clear existing
    cursor.execute("DELETE FROM moderation_terms")
    cursor.execute("DELETE FROM moderation_terms_fts")
    
    cursor.executemany("""
        INSERT INTO moderation_terms (term, category, severity, language, active)
        VALUES (?, ?, ?, ?, ?)
    """, terms)
    
    conn.commit()
    conn.close()
    print("Seeding complete.")

if __name__ == "__main__":
    seed()
