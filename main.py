import pandas as pd
import matplotlib.pyplot as plt
import sys

# =========================
# 1. CONTRATOS
# =========================

df = pd.read_csv("Tabla estadística.csv", thousands=".")

contract_cols = df.columns[3:]
contract_values = df.iloc[0, 3:].astype(float)

def parse_contract_quarter(q):
    """
    Convierte columnas tipo:
    '1r tr 2014', '2n tr 2014', '3r tr 2014', '4t tr 2014'
    en Periodos trimestrales de pandas.
    """
    parts = q.split()
    quarter_raw = parts[0]
    year = parts[-1]

    quarter = quarter_raw[0]

    return pd.Period(f"{year}Q{quarter}", freq="Q")

contract_index = [parse_contract_quarter(q) for q in contract_cols]

contracts_series = pd.Series(
    contract_values.values,
    index=contract_index,
    name="contratos"
)

contracts_last = contracts_series[-30:]
contracts_pct_variation = contracts_last.pct_change() * 100

contract_labels = [
    f"{period.year} T{period.quarter}"
    for period in contracts_last.index
]


# =========================
# 2. GRÁFICO CONTRATOS
# =========================

plt.figure(figsize=(14, 5))
plt.plot(range(len(contracts_last)), contracts_last.values)
plt.xticks(
    ticks=range(0, len(contract_labels), 4),
    labels=contract_labels[::4],
    rotation=45
)
plt.ylabel("Contratos")
plt.title(
    f"{df.iloc[0, 2]} - {df.iloc[0, 0]} (Municipi) "
    f"(últimos 30 trimestres)"
)
#plt.tight_layout()
#plt.show()


# =========================
# 3. GRÁFICO VARIACIÓN CONTRATOS
# =========================

plt.figure(figsize=(14, 5))
plt.plot(range(len(contracts_pct_variation)), contracts_pct_variation.values)
plt.axhline(y=0, color="gray", linestyle="--", linewidth=0.8)
plt.xticks(
    ticks=range(0, len(contract_labels), 4),
    labels=contract_labels[::4],
    rotation=45
)
plt.ylabel("Variación (%)")
plt.title(
    f"Variación trimestral (%) - {df.iloc[0, 2]} - (Municipi)"
)
#plt.tight_layout()
#plt.show()


# =========================
# 4. POBLACIÓN
# =========================

df_pop = pd.read_csv("Tabla estadística población.csv", thousands=".")

pop_cols = df_pop.columns[2:]
pop_values = df_pop.iloc[0, 2:].astype(float)

month_map = {
    "ene": "01", "feb": "02", "mar": "03", "abr": "04",
    "may": "05", "jun": "06", "jul": "07", "ago": "08",
    "sep": "09", "oct": "10", "nov": "11", "dic": "12"
}

parsed_dates = []

for d in pop_cols:
    day, month_txt, year = d.split()
    month = month_map[month_txt.lower()]
    parsed_dates.append(pd.to_datetime(f"{year}-{month}-{day}"))

pop_series = pd.Series(
    pop_values.values,
    index=parsed_dates,
    name="poblacion"
)

pop_quarterly = pop_series.resample("Q").mean()
pop_quarterly.index = pop_quarterly.index.to_period("Q")

pop_last = pop_quarterly[-30:]
pop_pct_variation = pop_last.pct_change() * 100

pop_labels = [
    f"{period.year} T{period.quarter}"
    for period in pop_last.index
]


# =========================
# 5. GRÁFICO POBLACIÓN
# =========================

plt.figure(figsize=(14, 5))
plt.plot(range(len(pop_last)), pop_last.values)
plt.xticks(
    ticks=range(0, len(pop_labels), 4),
    labels=pop_labels[::4],
    rotation=45
)
plt.ylabel("Población")
plt.title(
    f"Población - {df_pop.iloc[0, 0]} ({df_pop.iloc[0, 1]}) "
    f"(últimos 30 trimestres)"
)
#plt.tight_layout()
#plt.show()
#sys.exit()

# =========================
# 6. GRÁFICO VARIACIÓN POBLACIÓN
# =========================

plt.figure(figsize=(14, 5))
plt.plot(range(len(pop_pct_variation)), pop_pct_variation.values)
plt.axhline(y=0, color="gray", linestyle="--", linewidth=0.8)
plt.xticks(
    ticks=range(0, len(pop_labels), 4),
    labels=pop_labels[::4],
    rotation=45
)
plt.ylabel("Variación (%)")
plt.title(
    f"Variación trimestral (%) - Población - {df_pop.iloc[0, 0]}"
)
#plt.tight_layout()
#plt.show()


# =========================
# 7. CONTRATOS POR CADA 100.000 HABITANTES
# =========================

combined = pd.DataFrame({
    "contratos": contracts_series,
    "poblacion": pop_quarterly
}).dropna()

combined["contratos_por_100k"] = (
    combined["contratos"] / combined["poblacion"] * 100000
)

combined["variacion_pct"] = combined["contratos_por_100k"].pct_change() * 100

combined = combined[-30:]

combined_labels = [
    f"{period.year} T{period.quarter}"
    for period in combined.index
]


# =========================
# 8. GRÁFICO CONTRATOS POR 100.000 HABITANTES
# =========================

plt.figure(figsize=(14, 5))
plt.plot(range(len(combined)), combined["contratos_por_100k"].values)
plt.xticks(
    ticks=range(0, len(combined_labels), 4),
    labels=combined_labels[::4],
    rotation=45
)
plt.ylabel("Contratos por 100.000 hab.")
plt.title(
    f"Contratos de alquiler por cada 100.000 habitantes - "
    f"{df.iloc[0, 0]} (Municipi)"
)
##plt.tight_layout()
#plt.show()
#sys.exit()


# =========================
# 9. GRÁFICO VARIACIÓN CONTRATOS POR 100.000 HABITANTES
# =========================

combined = combined[combined.index >= pd.Period("2021Q1", freq="Q")].copy()

combined_labels = [
    f"{period.year} T{period.quarter}"
    for period in combined.index
]

plt.figure(figsize=(14, 5))
plt.plot(range(len(combined)), combined["variacion_pct"].values)
plt.axhline(y=0, color="gray", linestyle="--", linewidth=0.8)
plt.xticks(
    ticks=range(0, len(combined_labels), 4),
    labels=combined_labels[::4],
    rotation=45
)
plt.ylabel("Variación (%)")
plt.title(
    "Variación trimestral (%) - Contratos por cada 100.000 habitantes"
)

media = combined["variacion_pct"].mean()
sigma = combined["variacion_pct"].std()
print(f"Media: %", media)
print(f"Sigma: %", sigma)

plt.tight_layout()
plt.show()

# =========================
# 10. MEDIA, SIGMA Y GRÁFICO SHEWHART
#     VARIACIÓN DE CONTRATOS POR 100.000 HABITANTES
# =========================

# =========================
# 10. MEDIA, SIGMA Y GRÁFICO SHEWHART
#     VARIACIÓN DE CONTRATOS POR 100.000 HABITANTES
# =========================

shewhart_data = combined["variacion_pct"].dropna()

media = shewhart_data.mean()
sigma = shewhart_data.std()

ucl = media + 3 * sigma
lcl = media - 3 * sigma

ucl_2 = media + 2 * sigma
lcl_2 = media - 2 * sigma

ucl_1 = media + sigma
lcl_1 = media - sigma

# =========================
# PREDICCIÓN
# Y_hat_t = Y_{t-4} * (1 + g)
# =========================

g = media / 100

prediction = shewhart_data.shift(4) * (1 + g)

print("Media de la variación (%):", round(media, 4))
print("Sigma / desviación estándar:", round(sigma, 4))
print("Límite superior de control (+3σ):", round(ucl, 4))
print("Límite inferior de control (-3σ):", round(lcl, 4))

shewhart_labels = [
    f"{period.year} T{period.quarter}"
    for period in shewhart_data.index
]

out_of_control_mask = (shewhart_data > ucl) | (shewhart_data < lcl)

plt.figure(figsize=(14, 6))

x = range(len(shewhart_data))
y = shewhart_data.values

# Serie real
plt.plot(
    x,
    y,
    marker="o",
    label="Variación real"
)

# Serie predicha
plt.plot(
    range(len(prediction)),
    prediction.values,
    marker="x",
    linestyle="--",
    label=f"Predicción: Y(t-4) × (1 + {g:.2%})"
)

# Puntos fuera de control
plt.scatter(
    [i for i, is_out in enumerate(out_of_control_mask) if is_out],
    shewhart_data[out_of_control_mask].values,
    color="red",
    s=80,
    zorder=5,
    label="Fuera de control"
)

# Línea central
plt.axhline(
    y=media,
    color="black",
    linestyle="-",
    linewidth=1,
    label=f"Media = {media:.2f}%"
)

# Límites 3 sigma
plt.axhline(
    y=ucl,
    color="red",
    linestyle="--",
    linewidth=1,
    label=f"+3σ = {ucl:.2f}%"
)

plt.axhline(
    y=lcl,
    color="red",
    linestyle="--",
    linewidth=1,
    label=f"-3σ = {lcl:.2f}%"
)

# Límites 2 sigma
plt.axhline(
    y=ucl_2,
    color="orange",
    linestyle="--",
    linewidth=0.8,
    label=f"+2σ = {ucl_2:.2f}%"
)

plt.axhline(
    y=lcl_2,
    color="orange",
    linestyle="--",
    linewidth=0.8,
    label=f"-2σ = {lcl_2:.2f}%"
)

# Límites 1 sigma
plt.axhline(
    y=ucl_1,
    color="gray",
    linestyle=":",
    linewidth=0.8,
    label=f"+1σ = {ucl_1:.2f}%"
)

plt.axhline(
    y=lcl_1,
    color="gray",
    linestyle=":",
    linewidth=0.8,
    label=f"-1σ = {lcl_1:.2f}%"
)

plt.xticks(
    ticks=range(0, len(shewhart_labels), 4),
    labels=shewhart_labels[::4],
    rotation=45
)

plt.ylabel("Variación trimestral (%)")
plt.title(
    "Gráfico de Shewhart - Variación de contratos por cada 100.000 habitantes"
)

plt.legend()
plt.tight_layout()
plt.show()


# =========================
# 11. RESIDUALES
#     e_t = Y_t - Y_hat_t
# =========================

residuals = shewhart_data - prediction

# Quitamos los NaN iniciales causados por shift(12)
residuals_clean = residuals.dropna()

residual_labels = [
    f"{period.year} T{period.quarter}"
    for period in residuals_clean.index
]

print("\nResumen de residuales:")
print(residuals_clean.describe())

plt.figure(figsize=(14, 5))

plt.plot(
    range(len(residuals_clean)),
    residuals_clean.values,
    marker="o",
    label="Residual"
)

plt.axhline(
    y=0,
    color="black",
    linestyle="-",
    linewidth=1,
    label="Residual = 0"
)

plt.xticks(
    ticks=range(0, len(residual_labels), 4),
    labels=residual_labels[::4],
    rotation=45
)

plt.ylabel("Residual")
plt.title(
    "Residuales: variación real - variación predicha"
)

plt.legend()
plt.tight_layout()
plt.show()

# =========================
# 12. SHEWHART DE RESIDUALES
# =========================

residual_mean = residuals_clean.mean()
residual_sigma = residuals_clean.std()

residual_ucl = residual_mean + 3 * residual_sigma
residual_lcl = residual_mean - 3 * residual_sigma

plt.figure(figsize=(14, 6))

plt.plot(
    range(len(residuals_clean)),
    residuals_clean.values,
    marker="o",
    label="Residual"
)

plt.axhline(
    y=residual_mean,
    color="black",
    linestyle="-",
    linewidth=1,
    label=f"Media = {residual_mean:.2f}"
)

plt.axhline(
    y=residual_ucl,
    color="red",
    linestyle="--",
    linewidth=1,
    label=f"+3σ = {residual_ucl:.2f}"
)

plt.axhline(
    y=residual_lcl,
    color="red",
    linestyle="--",
    linewidth=1,
    label=f"-3σ = {residual_lcl:.2f}"
)

plt.axhline(
    y=0,
    color="gray",
    linestyle=":",
    linewidth=1,
    label="0"
)

plt.xticks(
    ticks=range(0, len(residual_labels), 4),
    labels=residual_labels[::4],
    rotation=45
)

plt.ylabel("Residual")
plt.title(
    "Gráfico de Shewhart de los residuales"
)

plt.legend()
plt.tight_layout()
plt.show()

# =========================
# 13. HISTOGRAMA
#     VARIACIÓN DE CONTRATOS POR 100.000 HABITANTES
#     SOLO DESDE 2021 T1
# =========================

plt.figure(figsize=(10, 6))

plt.hist(
    shewhart_data,
    bins=15,
    edgecolor="black"
)

plt.axvline(
    media,
    linestyle="-",
    linewidth=1.5,
    label=f"Media = {media:.2f}%"
)

plt.axvline(
    media + sigma,
    linestyle="--",
    linewidth=1,
    label=f"+1σ = {media + sigma:.2f}%"
)

plt.axvline(
    media - sigma,
    linestyle="--",
    linewidth=1,
    label=f"-1σ = {media - sigma:.2f}%"
)

plt.axvline(
    media + 2 * sigma,
    linestyle=":",
    linewidth=1,
    label=f"+2σ = {media + 2 * sigma:.2f}%"
)

plt.axvline(
    media - 2 * sigma,
    linestyle=":",
    linewidth=1,
    label=f"-2σ = {media - 2 * sigma:.2f}%"
)

plt.xlabel("Variación trimestral (%)")
plt.ylabel("Frecuencia")
plt.title(
    "Histograma - Variación de contratos por cada 100.000 habitantes "
    "(desde 2021 T1)"
)

plt.legend()
plt.tight_layout()
plt.show()

# =========================
# 13. ERRORES PORCENTUALES Y MAPE
# =========================

# Y real
actual = shewhart_data

# Y predicha
forecast = prediction

# Juntamos ambas series y quitamos NaN generados por shift(12)
error_df = pd.DataFrame({
    "real": actual,
    "prediccion": forecast
}).dropna()

# Error porcentual
# e%_t = |((Y_t - Y_hat_t) / Y_t)| * 100
error_df["error_pct"] = (
  (error_df["real"] - error_df["prediccion"]).abs() / error_df["real"].abs()
) * 100

# Error porcentual absoluto
error_df["abs_error_pct"] = error_df["error_pct"].abs()

# MAPE
mape = error_df["abs_error_pct"].mean()

print("\nErrores porcentuales:")
print(error_df[["real", "prediccion", "error_pct", "abs_error_pct"]])

print("\nMAPE:", round(mape, 4), "%")

# =========================
# 14. GRÁFICO DE ERRORES PORCENTUALES
# =========================

error_labels = [
    f"{period.year} T{period.quarter}"
    for period in error_df.index
]

plt.figure(figsize=(14, 5))

plt.plot(
    range(len(error_df)),
    error_df["error_pct"].values,
    marker="o",
    label="Error porcentual"
)

plt.axhline(
    y=0,
    color="black",
    linestyle="-",
    linewidth=1,
    label="Error = 0%"
)

plt.xticks(
    ticks=range(0, len(error_labels), 4),
    labels=error_labels[::4],
    rotation=45
)

plt.ylabel("Error porcentual (%)")
plt.title(
    f"Errores porcentuales de predicción - MAPE = {mape:.2f}%"
)

plt.legend()
plt.tight_layout()
plt.show()

# =========================
# 16. MAE
#     Mean Absolute Error
# =========================

# Error absoluto en puntos porcentuales
error_df["abs_error"] = (
    error_df["real"] - error_df["prediccion"]
).abs()

# MAE
mae = error_df["abs_error"].mean()

print("\nErrores absolutos:")
print(error_df[["real", "prediccion", "abs_error"]])

print("\nMAE:", round(mae, 4), "puntos porcentuales")

# =========================
# 17. GRÁFICO DEL ERROR ABSOLUTO Y MAE
# =========================

mae_labels = [
    f"{period.year} T{period.quarter}"
    for period in error_df.index
]

plt.figure(figsize=(14, 5))

plt.plot(
    range(len(error_df)),
    error_df["abs_error"].values,
    marker="o",
    label="Error absoluto"
)

plt.axhline(
    y=mae,
    color="red",
    linestyle="--",
    linewidth=1,
    label=f"MAE = {mae:.2f} p.p."
)

plt.xticks(
    ticks=range(0, len(mae_labels), 2),
    labels=mae_labels[::2],
    rotation=45
)

plt.ylabel("Error absoluto en puntos porcentuales")
plt.title(
    "Error absoluto de predicción y MAE"
)

plt.legend()
plt.tight_layout()
plt.show()