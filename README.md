# Recommender System

Trust-based peer recommendation system for Virtual Learning Environments (VLEs), developed as an undergraduate thesis in Computer Science at the Federal University of Bahia (UFBA), together with the data used to evaluate it. The code of the simulator and of the statistical analyses is not part of this repository.

## Structure

```
recommender_system/
├── recommender/                      recommendation system
│   ├── incoming_data/                input data: student, profile and collaborations
│   ├── recommender_engine/           core of the recommender
│   │   ├── dimensions/               the four dimensions and the result of each one
│   │   ├── selection/                dimension selection policies
│   │   ├── aggregation/              score aggregation strategies
│   │   ├── explanation/              verdict and text of each recommendation
│   │   ├── recommender_system.py     runs the recommendation
│   │   ├── users.py                  evaluated pair and collaboration history
│   │   └── weight_config.py          weights of the dimensions
│   ├── tests/                        tests
│   └── main.py                       usage example
├── data/
│   ├── ipip_neo_120/                 IPIP-NEO-120 responses and file description
│   ├── delphi/                       answers and results of the three Delphi rounds
│   ├── classifications/              CNPq knowledge areas and ACM classification
│   ├── interests/                    list of hobbies
│   ├── ibge/                         population of Brazilian municipalities
│   └── survey_barbosa_maciel_2024/   survey with students on interpersonal trust
├── requirements.txt
└── README.md
```

## Running

Requires Python 3.10 or later.

```bash
pip install -r requirements.txt
python -m nltk.downloader stopwords rslp
cd recommender
python main.py                                # example: recommendations for the student Alice
python -m unittest discover -s tests -v       # tests
```

## Code

| Folder or file | Contents |
|---|---|
| `incoming_data/` | `User`, `DemographicData`, `Collaboration` and `RecommendationRequest` |
| `recommender_engine/dimensions/` | `Dimension` interface; `AffinityDimension`, `FriendsNetworkDimension`, `TrustScoreDimension` and `AttributePreferenceDimension`; `DimensionResult` (value, evidence level, reason, evidence and contribution) and `DimensionTypeEnum` |
| `recommender_engine/selection/` | `DimensionSelectionPolicy` interface; `AllDimensionsPolicy` and `ExcludeTrustScorePolicy` |
| `recommender_engine/aggregation/` | `AggregationStrategy` interface; `WeightedAverageAggregation` and `PriorityBasedAggregation` |
| `recommender_engine/explanation/` | `ExplanationBuilder`, `LevelThresholds`, `Recommendation`, `RecommendationLevel` and `EvidenceLevel` |
| `recommender_engine/recommender_system.py` | `RecommenderSystem`: selects the dimensions, computes each one, aggregates the scores and returns the list of `Recommendation` objects in decreasing order of score |

Each recommendation contains the final score (0 to 1), a verdict (highly recommended, recommended or slightly recommended) and a text with up to three reasons. The texts are generated in Portuguese.

## Data

| File | Contents | Source |
|---|---|---|
| `data/ipip_neo_120/IPIP120.dat` | 619,150 responses to the IPIP-NEO-120, in fixed-width format | Johnson (2014) |
| `data/ipip_neo_120/DAT120.doc` | description of the columns and coding of `IPIP120.dat` | Johnson (2014) |
| `data/delphi/delphi_rodadas.xlsx` | anonymized answers of the judges and statistics of each item in the three Delphi rounds (one sheet per round) | this work |
| `data/classifications/cnpq_tabela_areas_conhecimento.csv` | knowledge areas table: 9 major areas, 88 areas, 366 subareas and 872 specialties | CNPq (2025) |
| `data/classifications/acm_ccs_2012.csv` | 13 branches and 84 second-level concepts of the ACM classification, with Portuguese translation | ACM (2012) |
| `data/interests/hobbylist.csv` | list of hobbies, with name and type | Synthetic Student Profiles Dataset (Kaggle) |
| `data/ibge/POP2022_Municipios_20230622.csv` | population of the 5,570 Brazilian municipalities (latin-1 encoding, `;` separator) | IBGE (2023) |
| `data/survey_barbosa_maciel_2024/DataSet_2.xlsx` | answers and coding of the survey with 119 students on interpersonal trust in VLEs | Barbosa and Maciel (2024) |

`IPIP120.dat` has about 95 MB.

## Delphi panel

The panel rated 55 items: the relation between each of the 11 trust attributes and each of the five personality traits, on a scale from −3 (strong negative relation) to +3 (strong positive relation). The attributes are commitment, collaborative behavior, academic skills, ethical behavior, communication skills, socio-emotional skills, academic results, transparent behavior, reputation, egocentric behavior and evasive behavior; in the spreadsheet, attributes and traits keep their Portuguese names.

- **Judges:** four in round 1 and three in rounds 2 and 3.
- **Consensus:** at least three valid answers and at least 75% of the answers within one point of the median.
- **Stability:** an item without consensus is stable when its median changes by less than one point from the previous round.
- **Closing:** items with consensus or stable are closed; the others go to the next round, up to three rounds. The final value of each item is its median in the round in which it was closed.
- **Result:** 46 items closed with consensus in round 1, 3 in round 2 and 2 in round 3; 4 items ended without consensus.

Each sheet of `delphi_rodadas.xlsx` lists the items rated in that round, with the answer of each judge and the statistics of the item:

| Column | Meaning |
|---|---|
| `Área`, `Traço` | trust attribute and personality trait |
| `Juiz 1` to `Juiz 4` | answer of each judge; `não sei avaliar` means "I cannot evaluate" and does not count as a valid answer |
| `Respostas válidas` | number of valid answers |
| `Mediana`, `Mínimo`, `Máximo` | median, minimum and maximum of the valid answers |
| `Respostas a até 1 ponto da mediana (%)` | share of the answers within one point of the median |
| `Consenso` | whether the item reached consensus (`Sim`/`Não`) |
| `Mediana da rodada anterior` | median in the previous round (rounds 2 and 3) |
| `Situação após a rodada` | whether the item was closed or sent to the next round |

Judges are numbered by the order of their answers in round 1 and keep the same number in all rounds; judges 1, 3 and 4 took part in rounds 2 and 3. No information that identifies the judges is included.

Three items, all involving Neuroticism (academic results, reputation and egocentric behavior), were sent to round 2 by an earlier version of the consensus rule, which also required that no answer had the sign opposite to the median. This condition was removed: these items are counted as closed with consensus in round 1, and their round-2 answers are not included.

## References

- ASSOCIATION FOR COMPUTING MACHINERY (ACM). *The 2012 ACM Computing Classification System*. New York: ACM, 2012. Available at: https://dl.acm.org/ccs.
- BARBOSA, M. P.; MACIEL, R. S. P. Why Should I Trust You? A Survey on Interpersonal Trust in Virtual Learning Environment. In: BRAZILIAN SYMPOSIUM ON COMPUTERS IN EDUCATION (SBIE), 35., 2024, Rio de Janeiro. *Proceedings* [...]. Porto Alegre: SBC, 2024. p. 1263-1278. DOI: 10.5753/sbie.2024.242461.
- CONSELHO NACIONAL DE DESENVOLVIMENTO CIENTÍFICO E TECNOLÓGICO (CNPq). *Áreas do Conhecimento*. Brasília: CNPq, 2025.
- INSTITUTO BRASILEIRO DE GEOGRAFIA E ESTATÍSTICA (IBGE). *Prévia da população calculada com base nos resultados do Censo Demográfico 2022 até 25 de dezembro de 2022*. Rio de Janeiro: IBGE, 2023.
- JOHNSON, J. A. Measuring thirty facets of the Five Factor Model with a 120-item public domain inventory: Development of the IPIP-NEO-120. *Journal of Research in Personality*, v. 51, p. 78-89, 2014. Data: https://osf.io/tbmh5/.
- *Synthetic Student Profiles Dataset*. Kaggle. Available at: https://www.kaggle.com/datasets/anthonytherrien/synthetic-student-profiles-dataset.
