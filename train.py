"""
train.py - CLI script untuk melatih dan mengevaluasi model MLOps TodoList.
Jalankan: python train.py
"""

import json
from app.ml.service import retrain_model


def main() -> None:
    metrics = retrain_model()
    print("Model training selesai:")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
