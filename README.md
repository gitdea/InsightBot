# 🤖 InsightBot Turbo: Versão E-mail

O **InsightBot** é um agente inteligente de busca e análise de preços que automatiza a caça por ofertas. Ele varre grandes e-commerces (como Mercado Livre e Amazon), utiliza Inteligência Artificial para decidir qual é o melhor custo-benefício e envia um relatório detalhado direto para o e-mail do usuário.

---

## 🚀 Funcionalidades
* **Busca Multi-plataforma:** Varredura automática no Mercado Livre e Amazon.
* **Cérebro de IA (Luna AI):** Analisa os resultados para filtrar a oferta mais vantajosa.
* **Automação de Relatórios:** Salva os dados em planilhas locais e dispara e-mails com o resultado.
* **Interface Amigável:** Simples de usar via terminal.

---

### 🛠️ Tecnologias Utilizadas

Este projeto foi construído utilizando as melhores práticas de desenvolvimento Python, focando em automação, análise inteligente e segurança de dados:

* **Linguagem:** `Python 3.10+` — Base sólida para toda a lógica do bot.
* **Inteligência Artificial:** `OpenAI API (Luna AI)` — Utilizada para realizar a análise crítica dos dados e decidir o melhor custo-benefício.
* **Web Scraping:** `BeautifulSoup4` & `Requests` — Ferramentas responsáveis por minerar e extrair preços em tempo real dos e-commerces.
* **Manipulação de Dados:** `Pandas` — Biblioteca poderosa para organizar, filtrar e salvar as ofertas em planilhas Excel/CSV.
* **Automação de E-mail:** `smtplib` & `email.message` — Protocolos nativos para o disparo automático de relatórios diretamente para o usuário.
* **Segurança:** `python-dotenv` — Gerenciamento de variáveis de ambiente para garantir que chaves de API e senhas nunca fiquem expostas no código.

---

---

## 📦 Como instalar e rodar

1. **Clone o repositório:**
   
git clone [https://github.com/gitdea/InsightBot.git](https://github.com/gitdea/InsightBot.git)
   
---

 ## Entre na pasta:

cd InsightBot

---

## Crie e ative seu ambiente virtual:

python -m venv venv

# No Windows:

.\venv\Scripts\activate

---

## Instale as dependências:

pip install -r requirements.txt

---

## Configure suas chaves:
Crie um arquivo .env com suas credenciais de IA e e-mail.

---

## Execute o Bot:

python main.py

---

## 👤 Autora
Desenvolvido por Andrea Cruz (gitdea)

Especialista em automações e apaixonada por tecnologia Back-End.

---

Este projeto faz parte do meu portfólio de automações inteligentes.
