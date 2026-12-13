# Entity preservation and factual-consistency checks (50 docs)

entity_support = share of summary entities found in the source; source_coverage = share of source entities kept; reference_recall = share of conclusion entities kept. The Reference row compares the authors' own conclusion with the input, as a point of comparison.

| system                 |   docs |   avg_summary_entities |   entity_support |   source_coverage |   reference_recall |   total_unsupported_entities |   docs_with_unsupported_entity |   total_unsupported_numbers |   docs_with_flagged_sentence |
|:-----------------------|-------:|-----------------------:|-----------------:|------------------:|-------------------:|-----------------------------:|-------------------------------:|----------------------------:|-----------------------------:|
| Reference (conclusion) |     50 |                   1.78 |            0.882 |             0.362 |              1     |                           13 |                             10 |                           5 |                           42 |
| TextRank               |     50 |                   2.32 |            1     |             0.504 |              0.558 |                            0 |                              0 |                           0 |                            0 |
| DistilBART             |     50 |                   1.98 |            0.995 |             0.462 |              0.6   |                            1 |                              1 |                           0 |                            1 |
