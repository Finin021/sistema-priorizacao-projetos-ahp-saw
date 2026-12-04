"""Cenários controlados: projetos sintéticos com resultado esperado definido ANTES da execução.

Os projetos sintéticos usam os valores extremos observados na própria base, de modo que
os máximos e mínimos usados na normalização não mudam ao incluí-los.
"""
import pandas as pd
from config import CRITERIOS, COL_ID
import saw


def executar(base, pesos):
    mx = {c["campo"]: base[c["campo"]].max() for c in CRITERIOS}
    mn = {c["campo"]: base[c["campo"]].min() for c in CRITERIOS}
    # "pior" = maior necessidade de atenção ao risco; "melhor" = menor necessidade
    pior = {c["campo"]: (mx if c["sentido"] == "max" else mn)[c["campo"]] for c in CRITERIOS}
    melhor = {c["campo"]: (mn if c["sentido"] == "max" else mx)[c["campo"]] for c in CRITERIOS}
    casos = {
        "S1_DOMINANTE": pior,
        "S2_DOMINADO": melhor,
        # conflito: só a complexidade (C1) em maior risco x só recursos e fornecedores (C4 e C5) em maior risco
        "S3_COMPLEXO": {**melhor, "Complexity_Score": pior["Complexity_Score"]},
        "S4_RECURSOS_E_FORNECEDORES": {**melhor,
                                       "Resource_Availability": pior["Resource_Availability"],
                                       "Vendor_Reliability_Score": pior["Vendor_Reliability_Score"]},
    }
    sint = pd.DataFrame([{COL_ID: k, **v} for k, v in casos.items()])
    res = saw.pontuar(pd.concat([base, sint], ignore_index=True), pesos).set_index(COL_ID)
    pos = {k: int(res.loc[k, "Ranking"]) for k in casos}
    pont = {k: float(res.loc[k, "Pontuacao_SAW"]) for k in casos}
    n = len(res)
    linhas = [
        ("S1 dominância", "S1 em 1º lugar", f"S1 em {pos['S1_DOMINANTE']}º",
         pos["S1_DOMINANTE"] == 1),
        ("S2 dominado", "S2 entre os 5 últimos", f"S2 em {pos['S2_DOMINADO']}º de {n}",
         pos["S2_DOMINADO"] > n - 5),
        ("S3 x S4 conflito", "S3 à frente de S4 (peso de C1 maior que C4 + C5)",
         f"S3 = {pont['S3_COMPLEXO']:.3f} | S4 = {pont['S4_RECURSOS_E_FORNECEDORES']:.3f}",
         pont["S3_COMPLEXO"] > pont["S4_RECURSOS_E_FORNECEDORES"]),
    ]
    return pd.DataFrame(linhas, columns=["Cenário", "Resultado esperado", "Resultado obtido", "Atende?"])
