# Meu Ponto

Aplicativo desktop em Python para registrar horários de trabalho, pausas e saídas. A interface é feita com Tkinter e os registros são armazenados em um banco SQLite.

## Requisitos

- Python 3
- Tkinter (normalmente incluído nas instalações padrão do Python)

## Como executar

Abra um terminal nesta pasta e execute:

```powershell
python Ponto.py
```

Na primeira execução, o programa cria automaticamente o arquivo `ponto.db` nesta pasta para armazenar os registros.

## Como funciona

1. Selecione uma jornada: **6h + 15 min de pausa** ou **8h + 1h de almoço**.
2. Clique em **Entrada** para iniciar o expediente.
3. Use **Iniciar pausa** e **Voltar da pausa** para registrar o intervalo.
4. Clique em **Saída** para encerrar o expediente e confirmar o fechamento.
5. Consulte a tabela para ver os horários, o tempo trabalhado e o saldo diário.
6. Use **Exportar CSV** para salvar os registros ou **Excluir** para remover os itens selecionados.

O programa atualiza o relógio e o status a cada segundo. Calcula o tempo trabalhado descontando a pausa registrada; se a pausa ainda não foi encerrada, a contagem considera o momento atual. Diferenças de até 10 minutos em relação à jornada são tratadas como saldo zero. O rodapé mostra o total de horas extras e faltantes dos registros fechados no mês atual.

## Organograma do funcionamento

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'fontSize': '18px', 'lineColor': '#455A64', 'primaryTextColor': '#263238'}, 'flowchart': {'nodeSpacing': 45, 'rankSpacing': 55, 'curve': 'basis', 'htmlLabels': true}}}%%
flowchart TD
    A([Início]) --> B[Selecionar jornada]
    B --> C[Entrada]
    C --> D{Deseja registrar pausa?}

    D -->|Sim| E[Registrar início da pausa]
    E --> F[Registrar volta da pausa]
    D -->|Não| G[Saída]
    F --> G

    G --> H[Confirmar a saída]
    H --> I[(Banco SQLite: ponto.db)]
    I --> J[Descontar pausas e calcular horas]
    J --> K{Diferença <= 10 minutos?}
    K -->|Sim| L[Saldo zero]
    K -->|Não| M[Horas extras ou faltantes]
    L --> N[Atualizar tabela]
    M --> N
    N --> O{Deseja exportar ou excluir?}
    O -->|Exportar| P[Gerar arquivo CSV]
    O -->|Excluir| Q[Remover registro]
    O -->|Não| R([Fim])
    P --> R
    Q --> R

    classDef inicioFim fill:#4CAF50,color:#ffffff,stroke:#1B5E20,stroke-width:3px
    classDef jornada fill:#E3F2FD,color:#0D47A1,stroke:#1976D2,stroke-width:2px
    classDef banco fill:#E8EAF6,color:#1A237E,stroke:#3F51B5,stroke-width:2px
    classDef decisao fill:#FFF3E0,color:#E65100,stroke:#FB8C00,stroke-width:2px
    classDef resultado fill:#FFF8E1,color:#7A4E00,stroke:#FFA000,stroke-width:2px
    classDef fim fill:#607D8B,color:#ffffff,stroke:#37474F,stroke-width:3px

    class A inicioFim
    class R fim
    class B,C,E,F,G,H,J jornada
    class I banco
    class D,K,O decisao
    class L,M,N,P,Q resultado
```

## Arquivos gerados

- `ponto.db`: banco de dados local criado automaticamente na primeira execução.
- `meu_ponto.csv`: nome sugerido ao exportar os registros.

___


### Desenvolvedor: Leanderson Viana 🚀

