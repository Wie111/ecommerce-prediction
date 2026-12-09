# Olist experiment results

The orders CSV contained 99,441 records, with purchases from September 4,
2016 through October 17, 2018. SQLite checks found 99,441 customer rows,
96,096 distinct shoppers, 112,650 item rows, and zero unmatched orders.

| Snapshot | Shoppers | Repeat buyers |
| --- | ---: | ---: |
| June 1 training | 20,183 | 82 |
| July 1 test | 19,512 | 61 |

## Repurchase prediction

    Baseline F1: 0.0000
    Model F1: 0.0080
    Model average precision: 0.0060
    Model confusion matrix:
    [[11508  7943]
     [   29    32]]

The model caught 32 of 61 repeat buyers and raised 7,943 false alarms
at its default cutoff.

## Category recommendations

Top five categories based on purchases before July 1, 2018:

    cama_mesa_banho|9833
    beleza_saude|8037
    esporte_lazer|7698
    moveis_decoracao|7461
    informatica_acessorios|6981

The same five categories were recommended to every shopper. Across all
61 July repeat buyers, mean Precision@5 was 10.49% and mean Recall@5 was 51.64%.

The second dataset, extra model comparisons, personalized recommendations,
and the Streamlit dashboard are pending.
