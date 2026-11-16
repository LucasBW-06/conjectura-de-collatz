
from openpyxl import Workbook

# Recebe o limite
N = int(input("Digite o valor de N: "))

if N < 1:
    raise ValueError("N deve ser um inteiro positivo.")

# Cria a planilha (sobrescreve caso já exista)
wb = Workbook()
ws = wb.active
ws.title = "Conjectura de Collatz"

# Cabeçalhos
ws.append([
    "Número",
    "Quantidade de operações",
    "Regra ímpar",
    "Regra par",
    "Regra par (não potência de 2)",
    "Regra par (potência de 2)"
])

# Calcula a sequência para cada número
for numero in range(1, N + 1):

    x = numero

    operacoes = 0
    impar = 0
    par = 0
    par_nao_potencia = 0
    par_potencia = 0

    while x != 1:

        if x % 2 == 0:
            # Regra par
            par += 1
            operacoes += 1

            # Verifica se x é uma potência de 2
            if (x & (x - 1)) == 0:
                par_potencia += 1
            else:
                par_nao_potencia += 1

            x //= 2

        else:
            # Regra ímpar
            impar += 1
            operacoes += 1

            x = 3 * x + 1

    # Adiciona os resultados à planilha
    ws.append([
        numero,
        operacoes,
        impar,
        par,
        par_nao_potencia,
        par_potencia
    ])

# Ajusta a largura das colunas
for coluna in ws.columns:
    largura = max(len(str(celula.value)) for celula in coluna)
    ws.column_dimensions[coluna[0].column_letter].width = largura + 3

# Congela o cabeçalho e ativa filtros
ws.freeze_panes = "A2"
ws.auto_filter.ref = ws.dimensions

# Salva a planilha
nome_arquivo = "collatz.xlsx"
wb.save(nome_arquivo)

print(f"Planilha '{nome_arquivo}' gerada com sucesso!")
