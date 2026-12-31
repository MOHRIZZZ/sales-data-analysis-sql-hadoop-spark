# Makes deals.csv with 10,000 random sales deals (same data as the Colab version).
# deals.csv is already included. To make it again: pip install pandas numpy
import os

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
N = 10000
deals = pd.DataFrame({
    "id": range(1, N + 1),
    "salesperson": rng.choice(["Ali", "Sara", "Usman"], N),
    "source": rng.choice(["LinkedIn", "Email", "WhatsApp"], N),
    "value": rng.integers(500, 10001, N),
    "status": rng.choice(["won", "lost"], N, p=[0.4, 0.6]),
})

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "deals.csv")
deals.to_csv(path, index=False)
print("Saved", N, "deals to", path)
