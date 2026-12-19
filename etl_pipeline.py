import json
import csv
import sqlite3
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()

parser.add_argument(
    "--lote",
    choices=["initial", "update"],
    default="initial"
)

args = parser.parse_args()

pasta_dados = Path("data") / args.lote

def calcular_indicadores(cliques, impressoes, investimento, conversoes, receita):

    ctr = cliques / impressoes * 100 if impressoes > 0 else 0
    cpc = investimento / cliques if cliques > 0 else 0
    cpa = investimento / conversoes if conversoes > 0 else 0
    roas = receita / investimento if investimento > 0 else 0

    return ctr, cpc, cpa, roas

dados_tratados = []

with open(pasta_dados / "google_ads.csv", encoding="utf-8") as arquivo:

    dados_google = csv.DictReader(arquivo)

    for linha in dados_google:

        campanha = linha["campaign_name"]
        cliques = int(linha["clicks"])
        impressoes = int(linha["impressions"])
        investimento = float(linha["cost_brl"])
        conversoes = int(linha["conversions"])
        receita = float(linha["revenue_brl"])

        if cliques > impressoes:
            print("Registro inválido:", campanha)
            continue

        ctr, cpc, cpa, roas = calcular_indicadores(
    cliques,
    impressoes,
    investimento,
    conversoes,
    receita
)

        registro = {
            "data": linha["date"],
            "id_campanha": linha["campaign_id"],
            "plataforma": "Google Ads",
            "campanha": campanha,
            "cliques": cliques,
            "impressoes": impressoes,
            "investimento": investimento,
            "conversoes": conversoes,
            "receita": receita,
            "ctr": round(ctr, 2),
            "cpc": round(cpc, 2),
            "cpa": round(cpa, 2),
            "roas": round(roas, 2)
        }

        dados_tratados.append(registro)

with open(pasta_dados / "meta_ads.json", encoding="utf-8") as arquivo:

    dados_meta = json.load(arquivo)

    for linha in dados_meta["data"]:

        campanha = linha["campaign_name"]
        cliques = int(linha["clicks"])
        impressoes = int(linha["impressions"])
        investimento = float(linha["spend"])
        conversoes = int(linha["purchases"])
        receita = float(linha["purchase_value"])

        if cliques > impressoes:
            print("Registro inválido:", campanha)
            continue

        ctr, cpc, cpa, roas = calcular_indicadores(
            cliques,
            impressoes,
            investimento,
            conversoes,
            receita
        )

        registro = {
            "data": linha["date_start"],
            "id_campanha": linha["campaign_id"],
            "plataforma": "Meta Ads",
            "campanha": campanha,
            "cliques": cliques,
            "impressoes": impressoes,
            "investimento": investimento,
            "conversoes": conversoes,
            "receita": receita,
            "ctr": round(ctr, 2),
            "cpc": round(cpc, 2),
            "cpa": round(cpa, 2),
            "roas": round(roas, 2)
        }

        dados_tratados.append(registro)


print("Total de registros:", len(dados_tratados))

if not dados_tratados:
    print("Nenhum registro válido para exportação.")
    raise SystemExit(1)

with open("midia_consolidada.csv", "w", encoding="utf-8-sig", newline="") as arquivo:

    colunas = dados_tratados[0].keys()

    escritor = csv.DictWriter(
        arquivo,
        fieldnames=colunas,
        delimiter=";"
    )

    escritor.writeheader()
    escritor.writerows(dados_tratados)

print("Arquivo exportado com sucesso!")

conexao = sqlite3.connect("midia.db")
cursor = conexao.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS campanhas (
        data TEXT NOT NULL,
        id_campanha TEXT NOT NULL,
        plataforma TEXT NOT NULL,
        campanha TEXT,
        cliques INTEGER,
        impressoes INTEGER,
        investimento REAL,
        conversoes INTEGER,
        receita REAL,
        ctr REAL,
        cpc REAL,
        cpa REAL,
        roas REAL,

        PRIMARY KEY (data, plataforma, id_campanha)
    )
""")

cursor.executemany("""
    INSERT INTO campanhas (
        data, id_campanha, plataforma, campanha,
        cliques, impressoes, investimento,
        conversoes, receita, ctr, cpc, cpa, roas
    )
    VALUES (
        :data, :id_campanha, :plataforma, :campanha,
        :cliques, :impressoes, :investimento,
        :conversoes, :receita, :ctr, :cpc, :cpa, :roas
    )
    ON CONFLICT(data, plataforma, id_campanha)
    DO UPDATE SET
        campanha = excluded.campanha,
        cliques = excluded.cliques,
        impressoes = excluded.impressoes,
        investimento = excluded.investimento,
        conversoes = excluded.conversoes,
        receita = excluded.receita,
        ctr = excluded.ctr,
        cpc = excluded.cpc,
        cpa = excluded.cpa,
        roas = excluded.roas
""", dados_tratados)

conexao.commit()

cursor.execute("SELECT COUNT(*) FROM campanhas")

total = cursor.fetchone()[0]

print("Total de registros no banco:", total)

cursor.execute("""
    SELECT
        plataforma,
        COUNT(*) AS registros,
        SUM(impressoes) AS impressoes,
        SUM(cliques) AS cliques,
        SUM(conversoes) AS conversoes,
        ROUND(SUM(investimento), 2) AS investimento,
        ROUND(SUM(receita), 2) AS receita,

        ROUND(
            100.0 * SUM(cliques) /
            NULLIF(SUM(impressoes), 0), 2
        ) AS ctr,

        ROUND(
            SUM(investimento) /
            NULLIF(SUM(cliques), 0), 2
        ) AS cpc,

        ROUND(
            SUM(investimento) /
            NULLIF(SUM(conversoes), 0), 2
        ) AS cpa,

        ROUND(
            SUM(receita) /
            NULLIF(SUM(investimento), 0), 2
        ) AS roas

    FROM campanhas
    GROUP BY plataforma
    ORDER BY plataforma
""")

resultado = cursor.fetchall()

for linha in resultado:
    print(linha)
    
conexao.close()