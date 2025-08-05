import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from scipy.optimize import newton

st.set_page_config(page_title="Simulador Consórcio com CET", layout="wide")

st.title("📊 Simulador de Consórcio com CET")

# Entradas
col1, col2, col3 = st.columns(3)

with col1:
    valor_carta = st.number_input("Valor da Carta", min_value=0.0, format="%.2f")
    parcela_inicial = st.number_input("Parcela Inicial (até contemplação)", min_value=0.0, format="%.2f")
    parcelas_iniciais = st.number_input("Nº de Parcelas até Contemplação", min_value=0, format="%d")

with col2:
    prazo_pos = st.number_input("Prazo Pós-Contemplação (meses)", min_value=0, format="%d")
    adm_percent = st.number_input("Taxa de Administração (%)", min_value=0.0, format="%.2f")

with col3:
    fundo_reserva_percent = st.number_input("Fundo de Reserva (%)", min_value=0.0, format="%.2f")
    reducao_parcela_percent = st.number_input("Redução na Parcela Inicial (até contemplação) (%)", min_value=0.0, format="%.2f")

# Cálculos
taxa_adm = valor_carta * (adm_percent / 100)
fundo_reserva = valor_carta * (fundo_reserva_percent / 100)

# Parcela pós-contemplação calculada a partir da parcela inicial com redução
parcela_pos_contemplacao_reduzida = parcela_inicial * (1 - reducao_parcela_percent / 100)

# Fluxo de Caixa
fluxo_caixa = []

# Parcelas antes da contemplação
for _ in range(int(parcelas_iniciais)):
    fluxo_caixa.append(-parcela_inicial)

# Entrada do valor da carta no mês seguinte às parcelas iniciais
fluxo_caixa.append(valor_carta)

# Parcelas após a contemplação (já com redução sobre parcela inicial)
for _ in range(int(prazo_pos)):
    fluxo_caixa.append(-parcela_pos_contemplacao_reduzida)

# Função para calcular o VPL
def calcular_vpl(taxa):
    return sum(fc / (1 + taxa) ** i for i, fc in enumerate(fluxo_caixa))

# Função objetivo para encontrar TIR (quando VPL = 0)
def funcao_objetivo(taxa):
    return calcular_vpl(taxa)

try:
    cet_mensal = newton(funcao_objetivo, x0=0.01)  # Chute inicial 1% ao mês
    cet_mensal_percentual = cet_mensal * 100
except RuntimeError:
    cet_mensal_percentual = None

# Resultados
st.subheader("📈 Resultado do CET (TIR)")
if cet_mensal_percentual is not None:
    st.markdown(f"**CET Mensal Aproximado:** {cet_mensal_percentual:.2f}%")
    st.markdown(f"**CET Anual Aproximado:** {(1 + cet_mensal) ** 12 - 1:.2%}")

    # Explicação didática
    st.subheader("💡 Entendendo o Resultado do CET")

    st.markdown(
        """
        O **CET (Custo Efetivo Total)** é a taxa que representa o custo real total do seu consórcio considerando todas as entradas e saídas de dinheiro ao longo do tempo, incluindo as parcelas pagas antes e depois da contemplação, o valor da carta e outras taxas embutidas.

        Aqui, calculamos o CET mensal, que é a taxa de retorno mensal efetiva do seu investimento no consórcio. Também mostramos o CET anualizado, que facilita a comparação com outras opções de crédito e investimentos.

        **Para você, cliente:**
        - O CET indica o custo real do consórcio, ou seja, quanto, em percentual ao mês ou ao ano, você está pagando efetivamente pelo serviço.
        - Um CET menor significa um custo menor.
        - Com isso, você pode comparar consórcios diferentes e tomar uma decisão mais informada.

        **Para o assessor:**
        - O CET ajuda a demonstrar para o cliente o custo real da operação, incluindo os efeitos das parcelas reduzidas após a contemplação e o valor recebido da carta.
        - É uma ferramenta importante para negociação e esclarecimento de dúvidas.
        - Permite analisar diferentes cenários variando parcelas, prazos, taxas e reduções.

        Caso o cálculo não seja possível, revise os valores inseridos, pois dados inconsistentes podem impedir a determinação da taxa interna de retorno.
        """
    )
else:
    st.error("Não foi possível calcular o CET. Verifique os dados inseridos e tente novamente.")

# Tabela do fluxo
df_fluxo = pd.DataFrame({
    "Mês": list(range(len(fluxo_caixa))),
    "Fluxo de Caixa (R$)": fluxo_caixa,
    "Saldo Acumulado (R$)": np.cumsum(fluxo_caixa)
})

st.subheader("📋 Fluxo de Caixa")
st.dataframe(df_fluxo.style.format({"Fluxo de Caixa (R$)": "R$ {:.2f}", "Saldo Acumulado (R$)": "R$ {:.2f}"}))

# Gráfico
fig = go.Figure()
fig.add_trace(go.Scatter(x=df_fluxo["Mês"], y=df_fluxo["Saldo Acumulado (R$)"], mode='lines+markers', name='Saldo Acumulado'))
fig.update_layout(title="Saldo Acumulado ao Longo do Tempo", xaxis_title="Mês", yaxis_title="R$")
st.plotly_chart(fig, use_container_width=True)
