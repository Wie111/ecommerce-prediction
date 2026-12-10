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

## Repurchase Cutoff Experiment

I trained a logistic regression model on the May 1 snapshot. I compared
score cutoffs on the June 1 validation snapshot and selected the one
with the highest F1 score. I then applied the default cutoff and the
June-tuned cutoff to the same July 1 test shoppers using the same model.

| July test metric | Default cutoff (0.50) | June-tuned cutoff (0.617927) |
| --- | ---: | ---: |
| Precision | 0.42% | 1.30% |
| Recall | 45.90% | 9.84% |
| F1 | 0.0083 | 0.0229 |
| Repeat buyers caught | 28 of 61 | 6 of 61 |
| False alarms | 6,653 | 456 |

The tuned cutoff reduced false alarms by about 93%, but it also caught
22 fewer repeat buyers. Only 6 of the 462 shoppers flagged at the tuned
cutoff bought again. The higher cutoff made the model more selective,
but its precision was still low.

## Personalized Category Recommendations version #2 

I compared the shared top-five list with a personalized list for the
same 61 July repeat buyers. The personalized method ranked categories
each shopper bought in the previous 90 days and filled remaining slots
with popular categories from before July 1.

| Method | Shoppers | Precision@5 | Recall@5 |
| --- | ---: | ---: | ---: |
| Shared top five | 61 | 10.49% | 51.64% |
| Personalized top five | 61 | 13.11% | 64.75% |

Personalization improved Precision@5 by 2.62 percentage points and
Recall@5 by 13.11 percentage points in this July evaluation.

### Middle-ground cutoff

I selected the cutoff with the highest June validation precision among
cutoffs with at least 30% June recall. The selected cutoff was 0.554752.
On July, it achieved 0.50% precision, 32.79% recall, and an F1 of 0.0099.
It caught 20 of 61 repeat buyers and produced 3,977 false alarms.

Compared with the default cutoff, this rule avoided 2,676 false alarms
and caught 8 fewer repeat buyers. Compared with the higher cutoff, it
caught 14 more repeat buyers but produced more false alarms. July had
already been examined, so this is a follow-up comparison.
