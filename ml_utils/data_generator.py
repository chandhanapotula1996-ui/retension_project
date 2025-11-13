# data_generator.py
import pandas as pd
import numpy as np

# ---- Step 1. Set random seed for reproducibility ----
np.random.seed(42)

# ---- Step 2. Generate synthetic data ----
n_samples = 200  # you can change this to any number

ages = np.random.randint(20, 70, n_samples)
incomes = np.random.randint(30000, 2000000, n_samples)
genders = np.random.choice(['Male', 'Female'], n_samples)

# ---- Step 3. Define simple rule for 'purchased' ----
# (just for synthetic realism, not real data)
purchased = (
    (ages > 30).astype(int)
    + (incomes > 80000).astype(int)
    + (genders == 'Male').astype(int)
)
purchased = (purchased > 1).astype(int)  # threshold to make 0/1

# ---- Step 4. Create DataFrame ----
df = pd.DataFrame({
    'age': ages,
    'income': incomes,
    'gender': genders,
    'purchased': purchased
})

# ---- Step 5. Save dataset ----
df.to_csv('data/test_customer_data.csv', index=False)

print("✅ Synthetic dataset generated and saved as 'train_customer_data.csv'")
print(df.head())
