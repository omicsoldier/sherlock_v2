#!/usr/bin/env python3
"""Puntúa nuestros candidatos con el modelo de Fu et al. 2025 ya entrenado.

Carga los pesos que dejó el entrenamiento, consume las dos codificaciones que
produjeron sus propios scripts y escribe la actividad predicha de cada
candidato. El escalador de las características descriptivas se reajusta sobre
el conjunto de entrenamiento, porque es el que el modelo vio.
"""
import os
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.preprocessing import StandardScaler

BASE = Path(os.environ.get("FU_WORKDIR", "fu_work")).resolve()
sys.path.insert(0, str(BASE / "run"))
from Model import MultiModalCNN  # noqa: E402


def main() -> int:
    dev = torch.device("cpu")

    # el escalador, ajustado como en el entrenamiento
    tr = pd.read_csv(BASE / "LwaCas13a_Regression_Data"
                     / "train_regression_data_handcrafted.csv")
    y_tr = tr.iloc[:, 0]
    x_tr = tr.iloc[:, 1:][y_tr != -4]
    sc = StandardScaler().fit(x_tr)

    # nuestras guías, en las dos codificaciones de ellos
    f = pd.read_csv(BASE / "nuestras_feats.csv")
    x1 = sc.transform(f.iloc[:, 1:])
    d = pickle.load(open(BASE / "nuestras_onehot.pkl", "rb"))
    x2 = np.array(d["embeddings"])[:, 10:58]
    x2 = x2.reshape(x2.shape[0], 1, x2.shape[1], x2.shape[2])

    # el modelo, con los hiperparámetros por defecto de su script
    # los valores por defecto de su propio script, no inventados
    model = MultiModalCNN(2048, 256, 512, (x2.shape[2], x2.shape[3]), 1,
                          128, 128, (1, 8), (2, 1), (1, 1), (2, 1)).to(dev)
    pesos = BASE / "run" / "best_model_state.pth"
    if not pesos.is_file():
        print("ERROR: no hay pesos entrenados todavía", file=sys.stderr)
        return 1
    model.load_state_dict(torch.load(pesos, map_location=dev))
    model.eval()

    with torch.no_grad():
        # el forward devuelve (combinada, rama 1D, rama 2D); la del modelo de
        # dos ramas es la primera, que es la que usa su propio test_model
        combinada, _, _ = model(torch.tensor(x1, dtype=torch.float32),
                                torch.tensor(x2, dtype=torch.float32))
    pred = combinada.squeeze().cpu().detach().numpy().ravel()

    meta = pd.read_csv(BASE / "nuestras_guias.csv")[["gen", "rango"]]
    meta["actividad_fu"] = [round(float(x), 4) for x in pred]
    meta.to_csv(BASE / "predicciones_fu.csv", index=False)
    print(f"{len(meta)} candidatos puntuados")
    print(meta.sort_values("actividad_fu", ascending=False).to_string(
        index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
