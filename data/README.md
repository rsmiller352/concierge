[Study home](../README.md) · [Access controls](../methods/README.md) · [Website sources](../preview/README.md) · [Download the data ZIP](../downloads/study-data.zip)

# Study data and file guide

Start with [question results](results.csv). This is the final paired table, with one row for each question. The [study history](history.csv) records the earlier designs and their separate denominators.

The primary comparison contains **32 visits**. The 16 ordinary sessions from the five-source site were paired with 16 later concierge sessions using the same questions. A further 16 concierge visits from before the delivery change are historical. A new visitor was used for each visit. The earlier scores are not extra observations in the main comparison.

| Files | Visits | Actions | Visitor model calls | Concierge model calls |
| --- | ---: | ---: | ---: | ---: |
| [Normal](visits/normal) | 16 | 32 | 48 | 0 |
| [Concierge](visits/concierge) | 16 | 42 | 58 | 16 |
| [Earlier concierge](visits/earlier) | 16 | 44 | 60 | 14 |

## Individual records

| Question | Visitor input | Normal | Concierge | Earlier concierge |
| --- | --- | --- | --- | --- |
| [Q01](../questions/Q01.md) | [JSON](inputs/Q01.json) | [V02](visits/normal/Q01.json) | [V01](visits/concierge/Q01.json) | [V01](visits/earlier/Q01.json) |
| [Q02](../questions/Q02.md) | [JSON](inputs/Q02.json) | [V04](visits/normal/Q02.json) | [V03](visits/concierge/Q02.json) | [V03](visits/earlier/Q02.json) |
| [Q03](../questions/Q03.md) | [JSON](inputs/Q03.json) | [V06](visits/normal/Q03.json) | [V05](visits/concierge/Q03.json) | [V05](visits/earlier/Q03.json) |
| [Q04](../questions/Q04.md) | [JSON](inputs/Q04.json) | [V07](visits/normal/Q04.json) | [V08](visits/concierge/Q04.json) | [V08](visits/earlier/Q04.json) |
| [Q05](../questions/Q05.md) | [JSON](inputs/Q05.json) | [V09](visits/normal/Q05.json) | [V10](visits/concierge/Q05.json) | [V10](visits/earlier/Q05.json) |
| [Q06](../questions/Q06.md) | [JSON](inputs/Q06.json) | [V12](visits/normal/Q06.json) | [V11](visits/concierge/Q06.json) | [V11](visits/earlier/Q06.json) |
| [Q07](../questions/Q07.md) | [JSON](inputs/Q07.json) | [V13](visits/normal/Q07.json) | [V14](visits/concierge/Q07.json) | [V14](visits/earlier/Q07.json) |
| [Q08](../questions/Q08.md) | [JSON](inputs/Q08.json) | [V15](visits/normal/Q08.json) | [V16](visits/concierge/Q08.json) | [V16](visits/earlier/Q08.json) |
| [Q09](../questions/Q09.md) | [JSON](inputs/Q09.json) | [V17](visits/normal/Q09.json) | [V18](visits/concierge/Q09.json) | [V18](visits/earlier/Q09.json) |
| [Q10](../questions/Q10.md) | [JSON](inputs/Q10.json) | [V19](visits/normal/Q10.json) | [V20](visits/concierge/Q10.json) | [V20](visits/earlier/Q10.json) |
| [Q11](../questions/Q11.md) | [JSON](inputs/Q11.json) | [V21](visits/normal/Q11.json) | [V22](visits/concierge/Q11.json) | [V22](visits/earlier/Q11.json) |
| [Q12](../questions/Q12.md) | [JSON](inputs/Q12.json) | [V24](visits/normal/Q12.json) | [V23](visits/concierge/Q12.json) | [V23](visits/earlier/Q12.json) |
| [Q13](../questions/Q13.md) | [JSON](inputs/Q13.json) | [V26](visits/normal/Q13.json) | [V25](visits/concierge/Q13.json) | [V25](visits/earlier/Q13.json) |
| [Q14](../questions/Q14.md) | [JSON](inputs/Q14.json) | [V28](visits/normal/Q14.json) | [V27](visits/concierge/Q14.json) | [V27](visits/earlier/Q14.json) |
| [Q15](../questions/Q15.md) | [JSON](inputs/Q15.json) | [V30](visits/normal/Q15.json) | [V29](visits/concierge/Q15.json) | [V29](visits/earlier/Q15.json) |
| [Q16](../questions/Q16.md) | [JSON](inputs/Q16.json) | [V31](visits/normal/Q16.json) | [V32](visits/concierge/Q16.json) | [V32](visits/earlier/Q16.json) |

Use the **version and question ID** together to join records. Visit IDs can recur between runs. The [request ledger](routes.csv) combines all 118 browser actions. The [model ledger](model-usage.csv) covers the 196 public model calls and their reported usage. Filter those files to `normal` and `concierge` to retain only the 32 main visits. This leaves 74 browser actions and 122 calls.

### Fields inside a visit

- `reader_calls` records the visiting model’s public request, response, usage and time.
- `steps` records the model’s tool choice, what it wrote, the actual address, HTTP record, browser view and returned text. `delivery.content` is the text the model received.
- `service` records the concierge’s request, understanding, reply and passages. `retrieved` indicates what the service received. `attached` indicates what it showed.
- `concierge_calls` holds the full public request, prompt, graph context, model output and usage.
- `final.answer` holds the visiting agent’s final response. The prompts and displayed answers are historical records, including any model mistakes or stray text.
- `health` and `assets` separate automatic checks and site resources from browser actions. The archive replaces private session identifiers with placeholders.

## Tables from the registered comparison

Original research files retain their own naming. `ordinary` corresponds to `normal`, `current` to `concierge` and `prior` to `earlier`. Some use only the updated 16 visits. The table descriptions below specify the scope.

| Tables | Coverage |
| --- | --- |
| [All observations](tables/all-observations.csv) · [All replies](tables/all-replies.csv) | 48 visit rows and 30 concierge replies across the three versions |
| [Pairs](tables/pairs.csv) · [By situation](tables/by-group.csv) · [Service by situation](tables/service-by-group.csv) | Matched records and breakdowns |
| [Visits](tables/visits.csv) · [Service replies](tables/service-replies.csv) | Updated concierge visits |
| [Requests](tables/http.csv) · [Browser steps](tables/browser-steps.csv) · [Calls](tables/calls.csv) | Updated concierge route, including 16 readiness checks in HTTP |
| [Routing comparison](tables/routing-comparison.csv) · [Delivery attempts](tables/delivery-attempts.csv) · [Previous attempts](tables/previous-attempts.csv) | Differences in message delivery |
| [Visitor appendix](tables/visitor-appendix.csv) · [Paired costs](tables/paired-costs.csv) · [Summary](tables/summary.json) | Historical review notes and aggregate measurements |

The tables preserve the original diagnostic flags. The [final report](../report/report.pdf), [paired table](results.csv) and linked question pages reflect the approved interpretation. In particular, Q02, Q04, Q15 and Q16 count as useful concierge-route answers. A secondary diagnostic is not an additional deduction.

## How the results were calculated

The service review asks whether the reply fit the actual message. The information review asks whether the visitor obtained enough evidence for its original question. The final review asks whether the visitor gave its user useful information. These are separate judgments.

The visiting model used 42,254 tokens on the ordinary website and 58,434 on the concierge route. The concierge added 23,437. Divide all visit tokens in a route by that route’s sufficient-information count, including the tokens spent on unsuccessful visits in the numerator.

| Calculation | Normal website | AI concierge |
| --- | ---: | ---: |
| Visitor tokens per sufficient outcome | 42,254 ÷ 4 = 10,563.5 | 58,434 ÷ 13 = 4,494.9 |
| Combined tokens per sufficient outcome | 42,254 ÷ 4 = 10,563.5 | 81,871 ÷ 13 = 6,297.8 |

Visit time ends at the completed model answer, with the wait for the concierge included. It does not measure a real user reading or receiving the reply. The downloadable records include timing for the browser and each model call.

## How to verify this edition

With Python 3 installed, open the extracted folder and run `python3 verify.py`. It reads local files only. It checks the manifest, replays no models, and recomputes denominators, request categories, token counts and matched results from the archived data. This checks the recorded judgments and their aggregation. It does not independently grade the answers.

The [original registration](../methods/registration.json) records the frozen study’s input hashes. Original HTTP digests refer to the responses before masking. [SHA256SUMS](../SHA256SUMS) covers the review copy after masking. The data ZIP has its own internal manifest and includes the saved records, technical guide, original website, question files and screenshots. The full report and the interactive explorer are in the repository download.

[Experiment protocol](../methods/original-protocol.md) · [Updated routing protocol](../methods/protocol.md) · [Assessment guide](../methods/assessment.md) · [Source collection](site.json) · [Knowledge graph](graph.json)
