import mplcursors
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.widgets import CheckButtons, Button

# ==========================================
# 1. LEITURA DA PLANILHA
# ==========================================

arquivo = "collatz.xlsx"
df = pd.read_excel(arquivo)

x = df.iloc[:, 0]
colunas = df.columns[1:]

# ==========================================
# 2. ESTATÍSTICAS
# ==========================================

print("\n========== ESTATÍSTICAS ==========\n")

for coluna in df.columns:
    dados = df[coluna].dropna()

    media = dados.mean()
    mediana = dados.median()

    frequencias = dados.value_counts()
    maior_frequencia = frequencias.max()

    if maior_frequencia == 1:
        moda = "Sem moda"
    else:
        modas = frequencias[
            frequencias == maior_frequencia
        ].index.tolist()
        moda = ", ".join(map(str, modas))

    print(f"Coluna: {coluna}")
    print(f"Moda: {moda}")
    print(f"Média: {media:.4f}")
    print(f"Mediana: {mediana:.4f}")
    print("-" * 40)

# ==========================================
# 3. CRIAÇÃO DO GRÁFICO
# ==========================================

fig, ax = plt.subplots(figsize=(14, 8))

plt.subplots_adjust(right=0.75, bottom=0.12)


graficos = {}

for coluna in colunas:
    linha, = ax.plot(
        x,
        df[coluna],
        linestyle="none",
        marker=".",
        markersize=3,
        label=coluna
    )

    graficos[coluna] = linha

ax.set_title("Conjectura de Collatz")
ax.set_xlabel("Número inicial (N)")
ax.set_ylabel("Quantidade de aplicações")
ax.grid(True, alpha=0.3)

# ==========================================
# 4. LIGAR/DESLIGAR GRÁFICOS
# ==========================================

ax_check = plt.axes([0.77, 0.35, 0.21, 0.35])

nomes = list(graficos.keys())

check = CheckButtons(
    ax_check,
    nomes,
    [True] * len(nomes)
)

ax_check.set_title("Exibir gráficos")

def alternar_grafico(nome):
    linha = graficos[nome]
    linha.set_visible(not linha.get_visible())

    legenda = ax.get_legend()
    if legenda:
        legenda.remove()

    visiveis = [
        linha for linha in graficos.values()
        if linha.get_visible()
    ]

    if visiveis:
        ax.legend(handles=visiveis, loc="upper left")

    fig.canvas.draw_idle()

check.on_clicked(alternar_grafico)

# ==========================================
# 5. ZOOM COM A RODA DO MOUSE
# ==========================================

def zoom(event):

    if event.inaxes != ax:
        return

    # Fator de zoom
    fator = 1.2

    if event.button == "up":
        escala = 1 / fator
    elif event.button == "down":
        escala = fator
    else:
        return

    # Posição do mouse
    x_mouse = event.xdata
    y_mouse = event.ydata

    x_min, x_max = ax.get_xlim()
    y_min, y_max = ax.get_ylim()

    # Distância do mouse até as extremidades
    largura = (x_max - x_min) * escala
    altura = (y_max - y_min) * escala

    proporcao_x = (x_mouse - x_min) / (x_max - x_min)
    proporcao_y = (y_mouse - y_min) / (y_max - y_min)

    # Novos limites
    ax.set_xlim(
        x_mouse - largura * proporcao_x,
        x_mouse + largura * (1 - proporcao_x)
    )

    ax.set_ylim(
        y_mouse - altura * proporcao_y,
        y_mouse + altura * (1 - proporcao_y)
    )

    fig.canvas.draw_idle()

fig.canvas.mpl_connect("scroll_event", zoom)

# ==========================================
# 6. MOVIMENTAÇÃO COM CLIQUE E ARRASTE
# ==========================================

movimento = {
    "ativo": False,
    "x": None,
    "y": None,
    "limites_x": None,
    "limites_y": None
}

def iniciar_movimento(event):

    if event.inaxes != ax or event.button != 1:
        return

    movimento["ativo"] = True
    movimento["x"] = event.xdata
    movimento["y"] = event.ydata
    movimento["limites_x"] = ax.get_xlim()
    movimento["limites_y"] = ax.get_ylim()

def mover(event):

    if not movimento["ativo"]:
        return

    if event.inaxes != ax:
        return

    dx = event.xdata - movimento["x"]
    dy = event.ydata - movimento["y"]

    xmin, xmax = movimento["limites_x"]
    ymin, ymax = movimento["limites_y"]

    ax.set_xlim(xmin - dx, xmax - dx)
    ax.set_ylim(ymin - dy, ymax - dy)

    fig.canvas.draw_idle()

def finalizar_movimento(event):
    movimento["ativo"] = False

fig.canvas.mpl_connect(
    "button_press_event",
    iniciar_movimento
)

fig.canvas.mpl_connect(
    "motion_notify_event",
    mover
)

fig.canvas.mpl_connect(
    "button_release_event",
    finalizar_movimento
)

# ==========================================
# 7. BOTÃO DE RESET
# ==========================================

limites_originais_x = ax.get_xlim()
limites_originais_y = ax.get_ylim()

ax_reset = plt.axes([0.80, 0.18, 0.15, 0.06])

botao_reset = Button(ax_reset, "Reset zoom")

def reset(event):
    ax.set_xlim(limites_originais_x)
    ax.set_ylim(limites_originais_y)
    fig.canvas.draw_idle()

botao_reset.on_clicked(reset)


# ==========================================
# 8. BOTÃO PARA LIGAR/DESLIGAR OS PONTOS
# ==========================================

ax_ligar = plt.axes([0.80, 0.10, 0.15, 0.06])

botao_ligar = Button(ax_ligar, "Ligar pontos")

pontos_ligados = False

def alternar_pontos(event):
    global pontos_ligados

    pontos_ligados = not pontos_ligados

    for linha in graficos.values():
        if pontos_ligados:
            linha.set_linestyle("-")
        else:
            linha.set_linestyle("none")

    botao_ligar.label.set_text(
        "Desligar pontos" if pontos_ligados
        else "Ligar pontos"
    )

    fig.canvas.draw_idle()

botao_ligar.on_clicked(alternar_pontos)

# ==========================================
#  9. TOOLTIP AO PASSAR O MOUSE SOBRE OS PONTOS
# ==========================================

cursor = mplcursors.cursor(
    list(graficos.values()),
    hover=True
)

@cursor.connect("add")
def mostrar_coordenadas(sel):

    # Recupera o índice do ponto selecionado
    indice = round(sel.index)

    # Recupera as coordenadas originais
    linha = sel.artist

    x = linha.get_xdata()[indice]
    y = linha.get_ydata()[indice]

    # Nome da série
    nome = linha.get_label()

    # Exibe as informações
    sel.annotation.set_text(
        f"Série: {nome}\n"
        f"X: {x:,.0f}\n"
        f"Y: {y:,.0f}"
    )

# ==========================================
# 10. EXIBIÇÃO
# ==========================================

ax.legend(loc="upper left")

plt.show()
