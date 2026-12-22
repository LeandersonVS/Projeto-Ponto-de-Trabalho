"""Relógio de ponto: jornadas de 6h (15 min de pausa) e 8h (1h de almoço)."""
import csv
import sqlite3
import tkinter as tk
from datetime import datetime, timedelta
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

# nome: (segundos de trabalho, segundos de pausa)
JORNADAS = {
    "6h + 15 min de pausa": (6 * 3600, 15 * 60),
    "8h + 1h de almoço": (8 * 3600, 3600),
}
TOLERANCIA = 10 * 60  # diferenças de até 10 min no dia não contam
BANCO = Path(__file__).with_name("ponto.db")

db = sqlite3.connect(BANCO)
db.row_factory = sqlite3.Row
db.execute("""CREATE TABLE IF NOT EXISTS ponto (
    id INTEGER PRIMARY KEY, jornada TEXT, entrada TEXT,
    pausa_ini TEXT, pausa_fim TEXT, saida TEXT)""")


def aberto():
    return db.execute("SELECT * FROM ponto WHERE saida IS NULL").fetchone()


def dt(texto):
    return datetime.fromisoformat(texto) if texto else None


def hm(segundos):
    minutos = int(abs(segundos)) // 60
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


def hora(texto):
    return dt(texto).strftime("%H:%M") if texto else "--"


def calcular(r):
    """Retorna (trabalhado, pausa, saldo) em segundos."""
    fim = dt(r["saida"]) or datetime.now()
    pausa = 0
    if r["pausa_ini"]:
        volta = dt(r["pausa_fim"]) or fim
        pausa = (volta - dt(r["pausa_ini"])).total_seconds()
    trabalhado = (fim - dt(r["entrada"])).total_seconds() - pausa
    saldo = trabalhado - JORNADAS[r["jornada"]][0]
    if abs(saldo) <= TOLERANCIA:
        saldo = 0
    return trabalhado, pausa, saldo


def marcar(campo):
    agora = datetime.now().isoformat(timespec="seconds")
    r = aberto()
    with db:
        if campo == "entrada":
            db.execute("INSERT INTO ponto (jornada, entrada) VALUES (?, ?)",
                       (escolha.get(), agora))
        else:
            if campo == "saida":
                if not messagebox.askyesno("Saída", "Encerrar o expediente?"):
                    return
                if r["pausa_ini"] and not r["pausa_fim"]:
                    db.execute("UPDATE ponto SET pausa_fim=? WHERE id=?",
                               (agora, r["id"]))
            db.execute(f"UPDATE ponto SET {campo}=? WHERE id=?", (agora, r["id"]))
    listar()
    atualizar_botoes()


def atualizar_botoes():
    r = aberto()
    pode = {
        "entrada": not r,
        "pausa_ini": r and not r["pausa_ini"],
        "pausa_fim": r and r["pausa_ini"] and not r["pausa_fim"],
        "saida": bool(r),
    }
    for campo, botao in botoes.items():
        botao["state"] = "normal" if pode[campo] else "disabled"
    if r:
        escolha.set(r["jornada"])
    escolha_box["state"] = "disabled" if r else "readonly"


def relogio():
    agora = datetime.now()
    lbl_hora["text"] = agora.strftime("%H:%M:%S")
    r = aberto()
    texto, cor = "Fora do expediente", "gray"
    if r:
        meta, pausa_prevista = JORNADAS[r["jornada"]]
        trabalhado, pausa, saldo = calcular(r)
        if r["pausa_ini"] and not r["pausa_fim"]:
            resta = pausa_prevista - pausa
            if resta >= 0:
                texto, cor = f"Em pausa. Faltam {hm(resta + 59)}", "blue"
            else:
                texto, cor = f"Pausa estourada em {hm(-resta)}", "red"
        elif saldo > 0:
            texto, cor = f"HORA EXTRA: {hm(saldo)}", "red"
        else:
            falta = max(meta - trabalhado, 0)
            desconto = pausa if r["pausa_fim"] else pausa_prevista
            saida = dt(r["entrada"]) + timedelta(seconds=meta + desconto)
            texto = (f"Trabalhado {hm(trabalhado)} | Falta {hm(falta)}\n"
                     f"Saída prevista: {saida:%H:%M}")
            cor = "green"
    lbl_status.config(text=texto, fg=cor)
    janela.after(1000, relogio)


def linhas():
    for r in db.execute("SELECT * FROM ponto ORDER BY entrada DESC"):
        trabalhado, _, saldo = calcular(r)
        fechado = r["saida"] is not None
        sinal = "+" if saldo > 0 else "-" if saldo < 0 else ""
        yield r["id"], (
            dt(r["entrada"]).strftime("%d/%m/%Y"), hora(r["entrada"]),
            hora(r["pausa_ini"]), hora(r["pausa_fim"]), hora(r["saida"]),
            hm(trabalhado) if fechado else "...",
            sinal + hm(saldo) if fechado else "...")


def listar():
    tabela.delete(*tabela.get_children())
    for ident, valores in linhas():
        tabela.insert("", "end", iid=ident, values=valores)
    mes = datetime.now().strftime("%Y-%m")
    saldos = [calcular(r)[2] for r in db.execute(
        "SELECT * FROM ponto WHERE saida IS NOT NULL AND entrada LIKE ?",
        (mes + "%",))]
    lbl_total["text"] = (
        f"Este mês: extras {hm(sum(s for s in saldos if s > 0))}  |  "
        f"faltantes {hm(sum(s for s in saldos if s < 0))}")


def exportar():
    caminho = filedialog.asksaveasfilename(
        defaultextension=".csv", initialfile="meu_ponto.csv",
        filetypes=[("CSV", "*.csv")])
    if caminho:
        with open(caminho, "w", newline="", encoding="utf-8-sig") as f:
            saida = csv.writer(f, delimiter=";")
            saida.writerow(COLUNAS)
            saida.writerows(valores for _, valores in linhas())


def excluir():
    selecao = tabela.selection()
    if selecao and messagebox.askyesno("Excluir", "Apagar o registro selecionado?"):
        with db:
            db.executemany("DELETE FROM ponto WHERE id=?", [(i,) for i in selecao])
        listar()
        atualizar_botoes()


janela = tk.Tk()
janela.title("Meu Ponto")
janela.geometry("720x520")

lbl_hora = tk.Label(janela, font=("Segoe UI", 36, "bold"))
lbl_hora.pack(pady=(10, 0))

escolha = tk.StringVar(value=list(JORNADAS)[1])
escolha_box = ttk.Combobox(janela, textvariable=escolha, values=list(JORNADAS),
                           state="readonly", width=28)
escolha_box.pack()

lbl_status = tk.Label(janela, font=("Segoe UI", 14, "bold"), height=2)
lbl_status.pack(pady=8)

quadro = tk.Frame(janela)
quadro.pack()
botoes = {}
for campo, nome in [("entrada", "Entrada"), ("pausa_ini", "Iniciar pausa"),
                    ("pausa_fim", "Voltar da pausa"), ("saida", "Saída")]:
    botoes[campo] = ttk.Button(quadro, text=nome, command=lambda c=campo: marcar(c))
    botoes[campo].pack(side="left", padx=4, ipady=6)

COLUNAS = ("Data", "Entrada", "Pausa", "Volta", "Saída", "Trabalhado", "Saldo")
tabela = ttk.Treeview(janela, columns=COLUNAS, show="headings")
for coluna in COLUNAS:
    tabela.heading(coluna, text=coluna)
    tabela.column(coluna, width=90, anchor="center")
tabela.pack(fill="both", expand=True, padx=10, pady=10)

rodape = tk.Frame(janela)
rodape.pack(fill="x", padx=10, pady=(0, 10))
lbl_total = tk.Label(rodape)
lbl_total.pack(side="left")
ttk.Button(rodape, text="Exportar CSV", command=exportar).pack(side="right")
ttk.Button(rodape, text="Excluir", command=excluir).pack(side="right", padx=4)

listar()
atualizar_botoes()
relogio()
janela.mainloop()