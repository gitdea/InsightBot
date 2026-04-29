
import os
import time
import csv
import requests
import urllib.parse  # 🛠️ Para garantir que caracteres especiais não quebrem o envio
from datetime import datetime
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright
from groq import Groq

# 🔐 Segurança e Configuração
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"

# --- 1. FUNÇÃO DE CONEXÃO COM O N8N (Configurada para E-mail) ---
def enviar_para_n8n(loja, produto, preco, veredito_ia):
    url_webhook = os.getenv("N8N_WEBHOOK_URL")
    
    # O dicionário com os dados que o n8n já está esperando (vimos lá nos testes)
    payload = {
        "loja": loja,
        "produto": produto,
        "preco": preco,
        "analise_luna": veredito_ia,
        "data_envio": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    }

    try:
        # Enviando os dados para o n8n
        response = requests.post(url_webhook, json=payload)
        
        if response.status_code == 200:
            print(f"🚀 Sucesso! Relatório do {produto} enviado para o e-mail.")
        else:
            print(f"⚠️ O n8n recebeu, mas retornou erro: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erro ao conectar com o n8n: {e}")
        
# --- 2. FUNÇÃO DE SALVAMENTO (CSV Local) ---
def salvar_no_csv(loja, produto, preco, veredito_ia):
    arquivo = "historico_comparativo.csv"
    colunas = ["Data", "Loja", "Produto", "Preço", "Análise da Luna"]
    arquivo_novo = not os.path.exists(arquivo)
    
    with open(arquivo, mode="a", newline="", encoding="utf-8-sig") as f:
        escritor = csv.DictWriter(f, fieldnames=colunas, delimiter=";")
        if arquivo_novo:
            escritor.writeheader()
        
        # Limpamos quebras de linha apenas para o CSV não bugar as linhas
        analise_csv = veredito_ia.replace("\n", " ")
        
        escritor.writerow({
            "Data": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "Loja": loja,
            "Produto": produto,
            "Preço": f"R$ {preco}",
            "Análise da Luna": analise_csv
        })
    print(f"📂 Registro salvo na planilha local.")

# --- 3. SCRAPERS ---
def buscar_mercado_livre(page, produto):
    print(f"🔎 Buscando no Mercado Livre...")
    url = f"https://lista.mercadolivre.com.br/{produto.replace(' ', '-')}"
    try:
        page.goto(url, wait_until="load", timeout=15000)
        page.wait_for_selector('.ui-search-layout__item', timeout=10000)
        anuncio = page.locator('.ui-search-layout__item').first
        titulo = anuncio.locator("h2, h3").first.inner_text()
        preco_texto = anuncio.locator(".andes-money-amount__fraction").first.inner_text()
        return {"loja": "Mercado Livre", "titulo": titulo, "preco": float(preco_texto.replace('.', ''))}
    except: return None

def buscar_amazon(page, produto):
    print(f"🔎 Buscando na Amazon...")
    url = f"https://www.amazon.com.br/s?k={produto.replace(' ', '+')}"
    try:
        page.set_extra_http_headers({"User-Agent": USER_AGENT})
        page.goto(url, wait_until="domcontentloaded", timeout=20000)
        page.wait_for_selector('[data-component-type="s-search-result"]', timeout=10000)
        anuncio = page.locator('[data-component-type="s-search-result"]').first
        titulo = anuncio.locator("h2 span").first.inner_text()
        preco_int = anuncio.locator(".a-price-whole").first.inner_text().replace('.', '').replace(',', '')
        return {"loja": "Amazon", "titulo": titulo, "preco": float(preco_int)}
    except: return None

def buscar_magalu(page, produto):
    print(f"🔎 Buscando na Magalu...")
    url = f"https://www.magazineluiza.com.br/busca/{produto.replace(' ', '+')}"
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=20000)
        page.wait_for_selector('[data-testid="product-card"]', timeout=10000)
        anuncio = page.locator('[data-testid="product-card"]').first
        titulo = anuncio.locator('[data-testid="product-title"]').inner_text()
        preco_texto = anuncio.locator('[data-testid="price-value"]').inner_text()
        preco_limpo = preco_texto.replace('R$', '').replace('.', '').replace(',', '.').strip()
        return {"loja": "Magalu", "titulo": titulo, "preco": float(preco_limpo)}
    except: return None

# --- 4. INTELIGÊNCIA E EXECUÇÃO ---
def analisar_com_luna(resultados):
    print(f"\n🧠 Luna AI analisando o melhor negócio...")
    lista_texto = "\n".join([f"- {r['loja']}: {r['titulo']} por R$ {r['preco']}" for r in resultados])
    prompt = f"Como especialista em compras, compare estas ofertas e diga qual é a melhor e por que. Seja detalhista na análise técnica: {lista_texto}"
    
    completion = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="llama-3.3-70b-versatile",
    )
    return completion.choices[0].message.content

def rodar_comparador(item):
    resultados = []
    with sync_playwright() as p:
        # headless=False para o vídeo mostrar o navegador trabalhando
        browser = p.chromium.launch(headless=False, slow_mo=1000) 
        
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        
        # 1. Busca Mercado Livre
        ml = buscar_mercado_livre(page, item)
        if ml: resultados.append(ml)
        
        # 2. Busca Amazon
        amz = buscar_amazon(page, item)
        if amz: resultados.append(amz)
        
        # A Magalu foi removida para garantir a fluidez do vídeo
        
        browser.close()

    if resultados:
        # Define o melhor preço entre ML e Amazon
        campeao = min(resultados, key=lambda x: x['preco'])
        veredito = analisar_com_luna(resultados)
        
        print("\n" + "="*40)
        print(f"🏆 MELHOR OFERTA ENCONTRADA: {campeao['loja']}")
        print(f"💰 Preço: R$ {campeao['preco']}")
        print("="*40)
        
        # Salva e envia o e-mail
        salvar_no_csv(campeao['loja'], campeao['titulo'], campeao['preco'], veredito)
        enviar_para_n8n(campeao['loja'], campeao['titulo'], campeao['preco'], veredito)
    else:
        print("❌ Nenhum resultado encontrado para comparar.")
        
if __name__ == "__main__":
    print("🤖 INSIGHTBOT TURBO: VERSÃO E-MAIL")
    busca = input("👉 O que deseja pesquisar hoje? ")
    rodar_comparador(busca)