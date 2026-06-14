import pandas as pd
import random
from datetime import datetime, timedelta

callers = [f"User{i}" for i in range(1, 21)]
receivers = [f"User{i}" for i in range(21, 41)]

rows = []

start = datetime(2026, 1, 1)

for _ in range(1000):

    caller = random.choice(callers)
    receiver = random.choice(receivers)

    rows.append([
        caller,
        receiver,
        start + timedelta(
            minutes=random.randint(0, 50000)
        ),
        random.randint(30, 1800),
        round(random.uniform(28.40, 28.55), 6),
        round(random.uniform(76.95, 77.10), 6)
    ])

df = pd.DataFrame(
    rows,
    columns=[
        "caller",
        "receiver",
        "start_time",
        "duration",
        "latitude",
        "longitude"
    ]
)

df.to_csv("data/ipdr.csv", index=False)

print("Dataset generated successfully!")