from pathlib import Path
import joblib

# Ruta absoluta del archivo .pkl
MODEL_PATH = (
    Path(__file__).resolve().parent.parent
    / "models"
    / "modelo_lead_score.pkl"
)


def load_model():
    """
    Carga el modelo de Machine Learning desde el archivo .pkl.
    """

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"No se ha encontrado el modelo: {MODEL_PATH}"
        )

    model = joblib.load(MODEL_PATH)

    return model