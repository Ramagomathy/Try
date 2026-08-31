import re

CONCEPTS = {
    "exam": [
        "examination",
        "exam",
        "test",
        "written examination",
        "written test",
        "computer based examination",
        "computer based test",
        "cbt",
    ],

    "conduct": [
        "conduct",
        "conducted",
        "held",
        "scheduled",
        "commence",
        "commencement",
        "take place",
    ],

    "schedule": [
        "schedule",
        "date",
        "dates",
        "shift",
        "session",
        "timing",
        "time",
    ],

    "candidate": [
        "candidate",
        "candidates",
        "applicant",
        "applicants",
    ],

    "recruitment": [
        "recruitment",
        "vacancy",
        "vacancies",
        "post",
        "posts",
        "appointment",
        "eligibility",
        "educational qualification",
        "qualification",
        "age limit",
        "pay level",
        "pay scale",
        "selection process",
    ],

    "result": [
        "result",
        "final result",
        "provisional result",
        "merit list",
        "selected candidates",
        "shortlisted candidates",
        "cut off",
        "cut-off",
        "marks",
        "allocation",
    ],

    "admit_card": [
        "admit card",
        "admission certificate",
        "hall ticket",
        "examination centre",
        "exam centre",
        "candidate login",
    ],

    "answer_key": [
        "answer key",
        "answer keys",
        "response sheet",
        "response sheet(s)",
        "provisional answer key",
    ],
}

CATEGORY_WEIGHTS = {

    "exam_notice": {
        "exam": 3,
        "conduct": 3,
        "schedule": 2,
        "candidate": 1,
    },

    "recruitment": {
        "recruitment": 3,
    },

    "result": {
        "result": 4,
    },

    "admit_card": {
        "admit_card": 5,
    },

    "answer_key": {
        "answer_key": 5,
    },
}


def normalize_text(text:str)->str:
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def detect_concepts(text:str):
    text = normalize_text(text)
    detected = {}
    for concept, phrases in CONCEPTS.items():
        matches = []
        for phrase in phrases:
            if phrase in text:
                matches.append(phrase)
        if matches:
            print("="*80)
            print("Matches:",matches)
            print("="*80)
            detected[concept] = matches
    return detected

def calculate_score(detected):
    scores = {}
    for category, weights in CATEGORY_WEIGHTS.items():
        score = 0
        for concept, weight in weights.items():
            if concept in detected:
                score+=weight
        print("="*80)
        print("category:",category)
        print("score",score)
        print("="*80)
        scores[category] = score
    return scores

def classify_document(text: str):
   detected = detect_concepts(text)
   scores = calculate_score(detected)

#    print("scores:",scores)
#    print("key",scores.get)
   predicted_category = max(scores, key = scores.get)
   highest_score = scores[predicted_category]

   if highest_score == 0:
       predicted_category = "unknown"
   return{
       "category":predicted_category,
       "score": highest_score,
       "scores": scores,
       "detected": detected,

    }


from pathlib import Path
import json
if __name__ == "__main__":
    text_dir = Path("data/text")
    OUTPUT_FILE = Path("data/classification_result.json")
    results = []
    for text_file in text_dir.glob("*.txt"):
        text = text_file.read_text(encoding="utf-8")
        result = classify_document(text)

        results.append({
            "file": text_file.name,
            "category": result["category"],
            "score": result["score"],
            "scores": result["scores"],
            "detected": result["detected"]
        })

        print(
            f"{text_file.name:50} "
            f"→ {result['category']:15} "
            f"score={result['score']}"
        )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FILE.write_text(
        json.dumps(results, indent=2),
        encoding="utf-8"
    )

    print()
    print(f"Processed {len(results)} files")
    print(f"Results saved to {OUTPUT_FILE}")  