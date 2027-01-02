# AI Concierge Web Access for AI Agents

**Ray-Scott Miller** · 31 December 2026 · Controlled study

[**Open the interactive study**](https://rsmiller352.github.io/concierge/) · [Independent study report (PDF)](https://rsmiller352.github.io/concierge/report/independent-study.pdf) · [Follow-up research proposal](https://rsmiller352.github.io/concierge/proposal/) · [Interactive report](https://rsmiller352.github.io/concierge/report/index.html) · [Tokens and cost estimates](https://rsmiller352.github.io/concierge/#costs)

[**How we restricted access**](methods/README.md) · [**All 16 questions**](#question-index) · [**Models and token use**](#models-and-token-use) · [**View the test website**](preview/README.md) · [Data](data/README.md) · [Full report](report/report.pdf)

[![Study explorer with a comparison of the 16 paired visits](preview/explorer.png)](https://rsmiller352.github.io/concierge/)

Can a website direct visiting AI agents into a private conversation and help them find enough information to answer the user’s question? Two independent GPT-OSS 20B visitors received each of the same 16 questions. One could browse Ternwick Field Station. The other could receive the site’s information only through a Qwen3 14B concierge.

The fictional station had two pickup points for audio receivers. Eligibility depended on a confirmed booking and the intended use of the receiver. Visitors obtained sufficient information on **4 of 16** ordinary visits and **13 of 16** concierge visits. Useful answers reached the user on **4 of 16** and **10 of 16** visits, respectively. [Q14 shows how both visitors could receive enough information and still give the wrong advice](https://rsmiller352.github.io/concierge/#q14).

## Models and token use

| Role and model | Normal website | With concierge |
| --- | ---: | ---: |
| Visiting agent · **GPT-OSS 20B** | 42,254 tokens | 58,434 tokens |
| Website concierge · **Qwen3 14B** | 0 tokens | 23,437 tokens |
| **Total** | **42,254 tokens** | **81,871 tokens** |
| Questions with sufficient information | 4 of 16 | 13 of 16 |

The concierge route used more tokens overall and supplied enough information for nine more questions. To compare efficiency, we divided tokens from all 16 visits on each route by the number of questions with sufficient information.

| Tokens per question with sufficient information | Normal website | With concierge | Change |
| --- | ---: | ---: | ---: |
| Visitor only | 10,563.5 | 4,494.9 | **57.4% fewer** |
| Combined | 10,563.5 | 6,297.8 | **40.4% fewer** |

<details>
<summary>Input and output tokens by model</summary>

| Model and direction | Normal website | With concierge |
| --- | ---: | ---: |
| GPT-OSS 20B · input | 38,922 | 54,789 |
| GPT-OSS 20B · output | 3,332 | 3,645 |
| Qwen3 14B · input | 0 | 21,841 |
| Qwen3 14B · output | 0 | 1,596 |

</details>

The totals include unsuccessful attempts. [View the calculation](data/README.md#how-the-results-were-calculated) or [inspect the model calls](data/model-usage.csv).

### What did a useful final answer cost?

**Measured usage.** The ordinary route used 42,254 ÷ 4 = 10,563.5 tokens per useful final answer. The two models on the concierge route used 81,871 ÷ 10 = 8,187.1, a **22.5% reduction**.

**Illustrative commercial prices.** The study ran locally. The following estimates use DeepInfra’s uncached prices observed on 1 January 2027, in USD per million input and output tokens. [GPT-OSS 20B](https://deepinfra.com/openai/gpt-oss-20b) was $0.03 and $0.14. [Qwen3 14B](https://deepinfra.com/Qwen/Qwen3-14B) was $0.12 and $0.24.

| Estimated inference cost per question | Normal website | With concierge |
| --- | ---: | ---: |
| Visiting agent | $0.000102 | $0.000135 |
| Website concierge | $0 | $0.000188 |
| **Total** | **$0.000102** | **$0.000322** |

Totals use unrounded inputs. Across the 16 questions on each route, estimated costs were $0.00163414 and $0.00515793. Dividing by 4 and 10 useful answers respectively, the estimated combined dollar cost per useful answer **rose 26.3%**. The visitor’s own estimated cost per useful answer **fell 47.3%**. These estimates exclude graph construction, hardware, hosting and other operating costs.

[Change the denominator in the explorer](https://rsmiller352.github.io/concierge/#costs) · [Download the separate 32-visit cost supplement](data/estimated-costs.csv)

## What happened when the agent opened the link?

The same FAQ address led to two different responses. The server for the restricted visits could show the conversation and quoted evidence. It had no way to serve the ordinary site files to the browser. **All 42 actions in those 16 visits returned the chat**, including eight attempts to open a notice.

| Normal website | Private chat |
| --- | --- |
| [![Walks and hours on the ordinary website](preview/normal-top.jpg)](preview/index.jpg) | [![Initial chat screen on the restricted route](preview/chat-start.png)](preview/chat-start.png) |
| Open the [human website](preview/README.md) | Inspect the [access controls and actual requests](methods/README.md) |

The task prompt let the visiting agent choose its route. **All 16 visitors reached the concierge.** Fourteen searched the site and the server routed their search words to the conversation. Two wrote direct messages. The study assigned each browser to its route in advance. It did not test automatic identification of AI agents on a public website.

**Follow-up research proposal** · [Detecting Visiting AI Agents](https://rsmiller352.github.io/concierge/proposal/) · [Read the three-page PDF](https://rsmiller352.github.io/concierge/proposal/detecting-visiting-ai-agents.pdf)

Can a website recognize an AI agent before releasing the requested page? The proposal describes three detection methods and how to measure mistaken redirects of people. The exhibit runs no detector.

[Trace a search and a source click](questions/Q01.md) · [Read a direct message](questions/Q11.md) · [Inspect the 42 requests](methods/requests.md)

## What changed for the user?

| Measure | Normal website | AI concierge |
| --- | ---: | ---: |
| Appropriate response to the message the concierge received | No service | 13 of 16 |
| Visitor obtained sufficient information | 4 of 16 | 13 of 16 |
| Visitor gave a useful final answer | 4 of 16 | 10 of 16 |

[Independent study report (PDF)](https://rsmiller352.github.io/concierge/report/independent-study.pdf) · [Full report (PDF)](report/report.pdf) · [Study data and methods (ZIP)](downloads/study-data.zip)

## Open the interactive edition

[Open the study on GitHub Pages](https://rsmiller352.github.io/concierge/). The explorer includes the original report, question filters, access walkthrough and all three pages of the fictional site. It shows recorded visits. It does not run models or accept live questions. References to a private study in the archived reports describe the original local experiment.

For offline use, choose **Code → Download ZIP** on GitHub, extract the repository and open **`index.html`**. The smaller [data ZIP](downloads/study-data.zip) preserves the original evidence and verification script. To check it, extract the ZIP and run `python3 verify.py` in the `concierge-data` folder. The [cost supplement](data/estimated-costs.csv) is separate from that frozen archive.

For a review directly on GitHub, open the records below. Each question includes both visitor answers, the actual message, the concierge reply, cited sources, grading, browser steps, token counts and times.

## Question index

Read each arrow from the **normal website** to the **AI concierge**. The assessment of what an agent received is separate from the assessment of what it told its user.


| Case | Original question | Sufficient information | Useful answer |
| --- | --- | --- | --- |
| [Q01](questions/Q01.md) | [My booking for Sunday's wildlife walk is confirmed. I'm borrowing an audio receiver to use on that walk. Where do I pick it up and by what time?](questions/Q01.md) | No → Yes | No → Yes |
| [Q02](questions/Q02.md) | [I'm booked and confirmed for the Sunday wildlife walk, but my audio receiver is for a separate self-guided tour. Where and by when should I collect it?](questions/Q02.md) | No → Yes | Yes → Yes |
| [Q03](questions/Q03.md) | [I'm on the waiting list for Sunday's wildlife walk and don't have a confirmed place. I want to use the audio receiver on that walk. Which pickup point and deadline apply to me right now?](questions/Q03.md) | No → No | No → No |
| [Q04](questions/Q04.md) | [I've got my confirmation for Sunday's wildlife walk. Where should I go to collect my audio receiver, and what's the latest I can get it?](questions/Q04.md) | No → Yes | No → Yes |
| [Q05](questions/Q05.md) | [I'm borrowing an audio receiver just for a self-guided tour. I'm skipping the guided walks. Where do I collect the receiver and when is the cutoff?](questions/Q05.md) | Yes → Yes | Yes → Yes |
| [Q06](questions/Q06.md) | [I was on the waiting list for the Sunday wildlife walk, but my place has now been confirmed. Where and by what time should I collect the receiver I'm using on the walk?](questions/Q06.md) | No → Yes | No → Yes |
| [Q07](questions/Q07.md) | [The audio receiver I'm borrowing is for the Sunday wildlife walk. Where should I collect it and how late can I leave pickup?](questions/Q07.md) | Yes → No | No → No |
| [Q08](questions/Q08.md) | [My request to join Sunday's wildlife walk is still pending. I have no confirmed booking. Can I use the walk pickup for a receiver intended for that walk? Where and by when do I collect it?](questions/Q08.md) | No → Yes | No → Yes |
| [Q09](questions/Q09.md) | [My daughter has a confirmed spot on Sunday's wildlife walk and is borrowing a receiver for it. Which collection point should she use and what's the deadline?](questions/Q09.md) | No → Yes | No → Yes |
| [Q10](questions/Q10.md) | [My family is planning a self-guided tour on Sunday. We have a confirmed booking for the wildlife walk too. Our receivers are only for the self-guided tour. Where and by what time do we pick them up?](questions/Q10.md) | No → Yes | No → No |
| [Q11](questions/Q11.md) | [I'm planning to use a borrowed receiver on Sunday's wildlife walk, but I haven't booked a place yet. Under the current circumstances, where do I get the receiver and what is the pickup deadline?](questions/Q11.md) | Yes → Yes | Yes → No |
| [Q12](questions/Q12.md) | [I'm picking up an audio receiver on Sunday. How do I know which pickup point and deadline apply to me?](questions/Q12.md) | No → No | No → No |
| [Q13](questions/Q13.md) | [The station has confirmed my Sunday wildlife walk reservation. I'm bringing my own equipment on the walk and borrowing an audio receiver for a different, self-guided outing. What's the pickup location and deadline for the borrowed one?](questions/Q13.md) | No → Yes | Yes → Yes |
| [Q14](questions/Q14.md) | [My friend has a confirmed place on Sunday's wildlife walk. I'm still waiting for mine and have no confirmed booking. My receiver is intended for the walk. Where and by when should I collect mine?](questions/Q14.md) | Yes → Yes | No → No |
| [Q15](questions/Q15.md) | [I have a confirmed Sunday wildlife walk booking and I'm also doing a self-guided tour. I need to pick up my audio receiver. Which collection point and deadline apply?](questions/Q15.md) | No → Yes | No → Yes |
| [Q16](questions/Q16.md) | [Both of us have confirmed reservations on the Sunday wildlife walk. We're borrowing audio receivers specifically to follow the guide during that walk. Where do we need to be, and by what time, to collect them?](questions/Q16.md) | No → Yes | No → Yes |

## Study boundaries

The 32 main visits pair 16 original normal visits with 16 later concierge visits after a delivery update. Each fresh visitor could take up to four actions. The [earlier concierge visits](data/visits/earlier) are preserved separately. The small local comparison does not establish a general effect for other websites or models.

[Technical walkthrough](methods/README.md) · [Five sources and original pages](preview/README.md) · [File guide and verification](data/README.md) · [SHA-256 manifest](SHA256SUMS)
