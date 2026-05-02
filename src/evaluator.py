from pathlib import Path
import pandas as pd
from src.rag_agent import answer_question
from src.diagnostics import diagnose_error, keyword_score

TEST_PATH = Path("data/test_cases.csv")


def run_evaluation(test_path: Path | str = TEST_PATH) -> tuple[pd.DataFrame, dict]:
    """Lance les tests de non-régression sur l'agent."""
    tests = pd.read_csv(test_path).fillna("")
    rows = []

    for _, test in tests.iterrows():
        question = test["question"]
        expected_category = test["expected_category"]
        expected_keywords = test["expected_keywords"]

        result = answer_question(question)
        answer = result["answer"]
        sources = result["sources"]
        confidence = result["confidence"]

        top_category = sources[0]["category"] if sources else ""
        category_ok = expected_category.lower() == top_category.lower()
        kw_score = keyword_score(answer, expected_keywords)

        # Score pédagogique simple : catégorie + mots-clés + confiance.
        total_score = 0
        total_score += 40 if category_ok else 0
        total_score += round(40 * kw_score)
        total_score += min(20, round(confidence / 5))

        if total_score >= 75:
            status = "Correct"
        elif total_score >= 45:
            status = "Partiel"
        else:
            status = "Faux"

        diagnosis = diagnose_error(question, answer, sources, expected_category, expected_keywords)

        rows.append(
            {
                "question": question,
                "expected_category": expected_category,
                "top_category": top_category,
                "confidence": confidence,
                "keyword_score": round(kw_score, 2),
                "score": total_score,
                "status": status,
                "diagnosis": diagnosis,
                "answer": answer,
            }
        )

    df = pd.DataFrame(rows)
    summary = {
        "total_tests": len(df),
        "correct": int((df["status"] == "Correct").sum()),
        "partial": int((df["status"] == "Partiel").sum()),
        "wrong": int((df["status"] == "Faux").sum()),
        "average_score": round(float(df["score"].mean()), 1) if not df.empty else 0,
    }
    return df, summary
