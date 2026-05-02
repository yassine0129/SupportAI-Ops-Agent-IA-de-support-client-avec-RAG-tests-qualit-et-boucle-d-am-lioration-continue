from pathlib import Path
import pandas as pd

FEEDBACK_PATH = Path("data/feedback_log.csv")


def save_feedback(question: str, answer: str, feedback: str, error_type: str, comment: str, path: Path | str = FEEDBACK_PATH) -> None:
    """Ajoute un feedback utilisateur dans un CSV."""
    path = Path(path)
    new_row = {
        "datetime": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
        "question": question,
        "answer": answer,
        "feedback": feedback,
        "error_type": error_type,
        "comment": comment,
    }

    if path.exists():
        df = pd.read_csv(path)
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    else:
        df = pd.DataFrame([new_row])

    df.to_csv(path, index=False)
