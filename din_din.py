import yfinance as yf
import pandas as pd
from ta.trend import MACD, SMAIndicator
import requests
import time

# --- CONFIGURAÇÕES DO TELEGRAM ---
TOKEN = "HTTP API:8607454548:AAF-dFKwfby_5XMksbAWWk5zR77ck2XOMIw"
CHAT_ID = "@eve_thorondor"

# --- LISTA DE ATIVOS (ADICIONE QUANTOS QUISER) ---
# Use o sufixo .SA para ações da B3
lista_ativos = ["PETR4.SA", "VALE3.SA", "ITUB4.SA", "BBAS3.SA", "BBDC4.SA", "ABEV3.SA"]

def enviar_telegram(mensagem):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage?chat_id={CHAT_ID}&text={mensagem}"
    try:
        requests.get(url)
    except Exception as e:
        print(f"Erro ao enviar Telegram: {e}")

def analisar_ativo(ticker):
    print(f"Analisando {ticker}...")
    
    # 1. Download de dados (1 ano para garantir histórico da MA72)
    dados = yf.download(ticker, period="1y", interval="1d", progress=False)
    
    if len(dados) < 72:
        print(f"Dados insuficientes para {ticker}")
        return

    # 2. Cálculos Técnicos
    # MACD
    indicator_macd = MACD(close=dados['Close'].squeeze())
    dados['MACD'] = indicator_macd.macd()
    dados['Sinal'] = indicator_macd.macd_signal()
    
    # Média Móvel 72
    sma_72 = SMAIndicator(close=dados['Close'].squeeze(), window=72)
    dados['MA72'] = sma_72.sma_indicator()

    # 3. Verificação do último candle (Hoje) e anterior (Ontem)
    ultimo_dia = dados.iloc[-1]
    dia_anterior = dados.iloc[-2]

    preco_atual = round(float(ultimo_dia['Close']), 2)
    ma72_atual = round(float(ultimo_dia['MA72']), 2)

    # --- LÓGICA DE DECISÃO ---
    # COMPRA: Cruzamento MACD p/ cima + Preço acima da MA72
    comprou = (ultimo_dia['MACD'] > ultimo_dia['Sinal']) and \
              (dia_anterior['MACD'] <= dia_anterior['Sinal']) and \
              (preco_atual > ma72_atual)

    # VENDA: Cruzamento MACD p/ baixo (Saída técnica)
    vendeu = (ultimo_dia['MACD'] < ultimo_dia['Sinal']) and \
             (dia_anterior['MACD'] >= dia_anterior['Sinal'])

    # 4. Envio de Alertas
    if comprou:
        msg = f"🚀 COMPRA: {ticker}\n💰 Preço: R$ {preco_atual}\n📈 Tendência de Alta (Acima da MA72)\n✅ MACD cruzou para CIMA."
        enviar_telegram(msg)
    elif vendeu:
        msg = f"⚠️ VENDA: {ticker}\n💰 Preço: R$ {preco_atual}\n📉 MACD cruzou para BAIXO."
        enviar_telegram(msg)

# --- EXECUÇÃO PRINCIPAL ---
if __name__ == "__main__":
    print("Iniciando monitoramento de mercado...")
    for ativo in lista_ativos:
        analisar_ativo(ativo)
        time.sleep(1)  # Pausa de 1 segundo entre ativos
    print("Análise concluída.")