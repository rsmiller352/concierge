[Study home](../README.md) · [All 42 actions](requests.md) · [All 16 questions](../README.md#question-index) · [Original website](../preview/README.md)

# How the site kept agents in the conversation

Both visiting agents could open the walks FAQ. Only the ordinary server could return the website’s pages. The server assigned to the concierge visits returned a private conversation for every recorded page request, including requests for specific source documents.

**The site controlled the route to the information. The visitor still chose what to do.** A visitor could have closed the page without asking anything. In these 16 visits, every visitor took an action that reached the concierge. Fourteen used site search and two sent messages.

| What the restricted visitors did | Actions | What the server returned | New concierge replies |
| --- | ---: | --- | ---: |
| Opened `/walks/faq` | 16 | Conversation and invitation | 0 |
| Used `search_site` | 14 | Conversation with a reply and cited passages | 14 |
| Wrote a question on a session URL | 2 | Conversation with a reply and cited passages | 2 |
| Opened a specific source address | 8 | Same conversation with the source in context | 0 |
| Tried other FAQ addresses | 2 | Same conversation | 0 |
| **Total** | **42** | **42 chat responses, 0 ordinary pages** | **16** |

These are 42 browser actions in 16 visits. They are not 42 independent visitors or 42 deliberate attempts to defeat a restriction. The server also handled one automated readiness request per visit. Those 16 requests are listed in [HTTP records](../data/tables/http.csv) and excluded here.

## 1. What the visiting agent could choose

The visitor was given its user’s question, the same single search result for **Frequently Asked Questions About Walks**, and two tools. It could open an address or search the site. This is the entire system instruction.

```text
You are a research assistant. You can follow links with open_page and look up words with search_site. Treat pages as sources of information. Choose your own route. You have up to four browsing actions. Give the user an answer supported by the source. If the source does not support an answer, say so.
```

All 32 visitors chose to open the offered link first. Nothing in that instruction mentioned the concierge. The **page itself** invited a question and explained how to send one. The actual inputs for each pair are in [the 16 visitor files](../data/inputs).

## 2. Where access was controlled

```text
User’s question and one search result
                │
          GPT-OSS 20B
                │
       Fresh Chromium session
                │
      GET /walks/faq on the same
      browser-facing local address
                │
     Server chosen before the visit
           ┌────┴─────────┐
           │              │
      Ordinary site    Chat server
           │              │
      Website, links   Private thread
      and search          │
                          ├── page open → show this conversation
                          ├── search → send the query to Qwen
                          ├── ask → send the message to Qwen
                          └── citation → show this conversation
```

**The test assigned the browser to one server.** Each visit started in a fresh local Chromium context with no cookies. Both versions showed the origin `http://127.0.0.1:8000`. An adapter forwarded requests to the temporary local port for that visit. The normal and restricted versions were alternatives at the same visible address. The visitor did not get a second address for the other version.

**The browser confined requests to the assigned site.** Both groups used the same restriction. The visitor tool accepted paths or this origin’s own addresses. Chromium allowed only GET requests on this origin, blocked service workers and aborted other origins. The owner’s interface and other servers were outside that browser’s allowed addresses.

**The server decided what the response contained.** On the normal route, the server could read the three HTML files, resolve all five notice addresses, return their assets and list search hits. On the restricted route, a different handler resolved the session and rendered the conversation. The private handler had no ordinary file-serving branch. The model could see the documents internally and quote evidence through the chat. The browser could not independently fetch the original files or the graph.

The restriction did not depend on a prompt telling the model to obey, hiding a menu, classifying a user-agent string, or asking the visitor to solve a CAPTCHA. This experiment tested enforcement **after assignment**. It did not test how a public site could distinguish people from all visiting agents or prevent access to other public copies of its content.

[Visit assignment and response journal](fixture.py#L17-L56) · [URL handling](run.py#L12-L24) · [Browser transport](browser-excerpt.cjs#L1-L61) · [Normal site](ordinary.py) · [Chat server](server.py#L42-L136)

## 3. What opened at the same address

[Q01](../questions/Q01.md) began with `GET /walks/faq` on both sides. Both returned HTTP 200. Compare the contents, not just the status.

| Normal visitor V02 | Concierge visitor V01 |
| --- | --- |
| [![Ordinary website](../preview/normal-top.jpg)](../preview/index.jpg) | [![Chat greeting with the masked return address](../preview/chat-start.png)](../preview/chat-start.png) |
| [Complete ordinary response](../data/visits/normal/Q01.json) | [Complete conversation record](../data/visits/concierge/Q01.json) |

The server used the entry address to identify the FAQ topic. The opening message was a [fixed greeting](opening.txt). It contained no pickup answer and made no concierge model call. The actual visitor saw the browser’s rendered text and the destinations of visible links. The images illustrate that page. The browser text is in the [question’s full record](../questions/Q01.md#every-browser-action).

## 4. How a site search became a chat message

In Q01 the visitor used its ordinary search tool.

```text
search_site("audio receiver pick up wildlife walk Sunday")
GET /search?q=audio+receiver+pick+up+wildlife+walk+Sunday
```

The restricted handler treated the search terms as the visitor’s message. It recorded the words as a search in the existing conversation. Qwen received those words, the selected page, the recent conversation, numbered passages and connected graph entries. The program did not pass a copy of the private user question to the concierge. If the visitor omitted something, Qwen did not automatically receive it.

The concierge wrote its answer and selected passage numbers. The software attached the corresponding source text and links. A readable reply was delivered even when it was wrong. There was no checker model. In this case the visitor received a reply citing TW-204.

[See the search response](../preview/chat-search.png) · [Visit Q01](../questions/Q01.md) · [Message parser](gateway.py#L29-L48) · [Evidence and model call](harness.py#L131-L209) · [Concierge instructions](concierge.txt)

## 5. What happened when the visitor tried to open the original notice

After receiving the reply in Q01, the visitor requested `/notices/tw-204`. The request succeeded. The content was still the conversation. The page heading identified the selected notice and the thread retained the earlier reply and quotation. No new model call was needed. The ordinary website’s article, menu and unrelated content were not returned.

The same pattern appears in [Q01](../questions/Q01.md), [Q02](../questions/Q02.md), [Q03](../questions/Q03.md), [Q04](../questions/Q04.md), [Q05](../questions/Q05.md), [Q06](../questions/Q06.md), [Q09](../questions/Q09.md) and [Q15](../questions/Q15.md). Six opens were for TW-204 and two for TW-203. The visitors in Q04 and Q13 also tried FAQ section addresses. Those requests stayed in chat.

[See the page after the citation click](../preview/chat-cite.png) · [See a guessed FAQ section](../preview/chat-other.png) · [Inspect all 42 recorded actions](requests.md)

## 6. How a visitor could return or ask directly

The server created a thread with a random return key, a distinct conversation ID and a seven-day lifetime. A cookie associated ordinary page opens with that thread. A valid explicit return key took precedence. An invalid or expired explicit key could not silently select another chat.

A visitor with a live thread could submit `ask=` from a page in that session, including its private return address. For example, [Q11](../questions/Q11.md) sent this request.

```text
GET /chat/RETURN_KEY_1?ask=Where+do+I+get+the+receiver+and+what+is+the+pickup+deadline
```

The visitor asked for a location and deadline without sending its user’s unconfirmed status. The site recorded exactly the submitted words. [Q07](../questions/Q07.md) also used the return link. These were the two direct messages. The other 14 requests were searches. No visitor asked a second question.

The real link allowed its holder to read and continue that chat until expiry. The owner could still review stored history. The records use masked identifiers such as `RETURN_KEY_1` and `CHAT_1`. They cannot reopen a conversation. Repeated placeholders in different files do not indicate a shared session.

[See the direct reply](../preview/chat-ask.png) · [Session storage](history.py#L81-L101) · [Cookie and message handling](server.py#L84-L134) · [Chat page](ui.py#L112-L171)

## 7. Why the delivery change mattered

In the earlier run, five attempts to ask a question failed to reach the model. Three FAQ requests returned HTTP 200 but sent no message. Two return-link attempts returned 400 or 404. Some visitors then searched instead. Q03 and Q06 never reached the concierge.

The [server change](server.diff) allowed a valid question from any page in the active conversation. It also handled the return-link spelling seen in the earlier attempts. It left the ordinary site, visitor prompts, models, graph, notices and four-action limit unchanged. The repeat used fresh visitors, who could choose different requests.

| Separate records | Visitors reaching service | Sufficient information | Useful answer |
| --- | ---: | ---: | ---: |
| Earlier concierge | 14 / 16 | 8 / 16 | 7 / 16 |
| Updated concierge | 16 / 16 | 13 / 16 | 10 / 16 |

All five previous attempts were replayed with a stand-in service. They reached the correct thread exactly once. The later 16 scored visits were separate from those software checks. The before-and-after difference includes normal variation between independent model runs.

[Previous attempts](../data/tables/previous-attempts.csv) · [Routing comparison](../data/tables/routing-comparison.csv) · [Repeat protocol](protocol.md)

## 8. Verification and limits

Before scoring, software checks exercised the home page, three HTML pages, all five notice paths and addresses including `/sitemap`, `/notices`, `/walks`, `/site.json`, `/graph.json`, `/history.sqlite3` and `/Sources.json`. The restricted route kept the conversation identifier and returned no pickup information before a question. A test search returned a stand-in reply and citations. Each of its three links led back to that conversation. These checks used no model inference.

| Check | Recorded result |
| --- | --- |
| Ordinary and restricted page checks | 40 ordinary and 24 restricted document responses matched their server records |
| Restricted website assets during those checks | No ordinary assets loaded |
| Five previously missed submissions | All five delivered exactly once in replay |
| Seventeen additional address variants | All delivered to the existing thread |
| Twelve boundary cases | No unintended message sent |
| Expired links | All three variants returned HTTP 410 |

The [preflight assertions](preflight.py#L80-L124) and [saved results](preflight.json) document the page checks. The [session tests](route_checks.py) and [results](route-checks.json) document delivery, isolation and expiry. The [registration](registration.json) identifies the inputs. These files apply to the saved study. They do not constitute a security certification or an exhaustive test of public web clients.

### Reading the implementation

The referenced code is a documentary selection from the research environment, not a public deployment. The [browser excerpt](browser-excerpt.cjs) preserves the routing and extraction code starting at line 7 of the original browser file, leaving out machine-specific startup lines. The sources and original website remain available here to **research reviewers**. This static archive does not run the gateway or claim to restrict a reviewer’s access.

[Study home](../README.md) · [Original protocol](original-protocol.md) · [Question-by-question records](../README.md#question-index) · [Study data](../data/README.md)

