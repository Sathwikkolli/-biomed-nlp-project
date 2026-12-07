# NER results on 100 BC5CDR test abstracts

| system     | match   | type     |   tp |   fp |   fn |   precision |   recall |     f1 |
|:-----------|:--------|:---------|-----:|-----:|-----:|------------:|---------:|-------:|
| Dictionary | strict  | CHEMICAL |  731 |  101 |  409 |      0.8786 |   0.6412 | 0.7414 |
| Dictionary | strict  | DISEASE  |  660 |  114 |  256 |      0.8527 |   0.7205 | 0.7811 |
| Dictionary | strict  | ALL      | 1391 |  215 |  665 |      0.8661 |   0.6766 | 0.7597 |
| Dictionary | lenient | CHEMICAL |  780 |   52 |  360 |      0.9375 |   0.6842 | 0.7911 |
| Dictionary | lenient | DISEASE  |  721 |   53 |  195 |      0.9315 |   0.7871 | 0.8533 |
| Dictionary | lenient | ALL      | 1501 |  105 |  555 |      0.9346 |   0.7301 | 0.8198 |
| SciSpaCy   | strict  | CHEMICAL |  834 |  152 |  306 |      0.8458 |   0.7316 | 0.7846 |
| SciSpaCy   | strict  | DISEASE  |  669 |  190 |  247 |      0.7788 |   0.7303 | 0.7538 |
| SciSpaCy   | strict  | ALL      | 1503 |  342 |  553 |      0.8146 |   0.731  | 0.7706 |
| SciSpaCy   | lenient | CHEMICAL |  899 |   87 |  241 |      0.9118 |   0.7886 | 0.8457 |
| SciSpaCy   | lenient | DISEASE  |  784 |   75 |  132 |      0.9127 |   0.8559 | 0.8834 |
| SciSpaCy   | lenient | ALL      | 1683 |  162 |  373 |      0.9122 |   0.8186 | 0.8629 |
