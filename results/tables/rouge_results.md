# ROUGE results on 50 structured PubMed abstracts

Reference = CONCLUSION section (avg 42.6 words). F1 values are means over documents.

| system     |   ROUGE-1 F1 |   ROUGE-2 F1 |   ROUGE-L F1 | ROUGE-1 F1 95% CI   | ROUGE-2 F1 95% CI   | ROUGE-L F1 95% CI   |   avg words |   compression |   novel bigrams |
|:-----------|-------------:|-------------:|-------------:|:--------------------|:--------------------|:--------------------|------------:|--------------:|----------------:|
| TextRank   |       0.3089 |       0.1121 |       0.1995 | [0.280, 0.337]      | [0.090, 0.137]      | [0.178, 0.222]      |        73.1 |         0.307 |           0.014 |
| DistilBART |       0.3146 |       0.0981 |       0.1972 | [0.286, 0.345]      | [0.074, 0.126]      | [0.173, 0.227]      |        45.1 |         0.189 |           0.05  |

## Precision / recall

| system     |   ROUGE-1 P |   ROUGE-1 R |   ROUGE-2 P |   ROUGE-2 R |   ROUGE-L P |   ROUGE-L R |
|:-----------|------------:|------------:|------------:|------------:|------------:|------------:|
| TextRank   |      0.2471 |      0.4448 |      0.0881 |      0.1666 |      0.1583 |      0.2907 |
| DistilBART |      0.3249 |      0.3395 |      0.098  |      0.1102 |      0.2042 |      0.2111 |

## Paired Wilcoxon signed-rank test

| metric   |   mean diff (DistilBART - TextRank) |   DistilBART better on (docs) |   Wilcoxon W |   p-value |
|:---------|------------------------------------:|------------------------------:|-------------:|----------:|
| ROUGE-1  |                              0.0057 |                            24 |          620 |    0.8708 |
| ROUGE-2  |                             -0.014  |                            23 |          498 |    0.2547 |
| ROUGE-L  |                             -0.0023 |                            26 |          603 |    0.7449 |
