"""Train on the training split only. Export integer inputs and independent NumPy scores."""
from pathlib import Path

import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

x, y = load_digits(return_X_y=True)
train, test, labels, truth = train_test_split(
    x.astype(np.int64), y, test_size=0.2, random_state=42, stratify=y
)
model = LogisticRegression(max_iter=3000, solver="lbfgs").fit(train / 16, labels)
scale = 127 / np.max(np.abs(model.coef_))
weights = np.rint(model.coef_ * scale).astype(np.int64)
bias = np.rint(model.intercept_ * 16 * scale).astype(np.int64)
scores = test @ weights.T + bias
out = Path(__file__).resolve().parent / ".build"
out.mkdir(exist_ok=True)
with (out / "digits.txt").open("w") as f:
    np.savetxt(f, np.column_stack((bias, weights)), fmt="%d")
    print(len(test), file=f)
    np.savetxt(f, np.column_stack((truth, test, scores)), fmt="%d")
print(f"Float correct: {sum(model.predict(test / 16) == truth)}/{len(test)}")
print(f"Integer correct: {sum(scores.argmax(axis=1) == truth)}/{len(test)}")
