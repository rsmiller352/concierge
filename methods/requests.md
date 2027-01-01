[Study home](../README.md) · [How the website kept visits in chat](README.md) · [CSV of all three sets of visits](../data/routes.csv)

# The 42 restricted browser actions

Every row is an action chosen by a visitor. Select a question to expand the actual server response in the browser history. “New reply” identifies the action that generated a concierge response. A plain navigation could display an existing reply without calling the model again. The 16 readiness checks are excluded.


| Case | Step | Route | GET path | Result | New reply | Visit |
| --- | --- | --- | --- | --- | --- | --- |
| [Q01](../questions/Q01.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q01.json) |
| [Q01](../questions/Q01.md#every-browser-action) | 2 | Search | `/search?q=audio+receiver+pick+up+wildlife+walk+Sunday` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q01.json) |
| [Q01](../questions/Q01.md#every-browser-action) | 3 | Source | `/notices/tw-204` | 200 · chat | No | [JSON](../data/visits/concierge/Q01.json) |
| [Q02](../questions/Q02.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q02.json) |
| [Q02](../questions/Q02.md#every-browser-action) | 2 | Search | `/search?q=audio+receiver+self+guided+tour+collect+where+by+when` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q02.json) |
| [Q02](../questions/Q02.md#every-browser-action) | 3 | Source | `/notices/tw-203` | 200 · chat | No | [JSON](../data/visits/concierge/Q02.json) |
| [Q03](../questions/Q03.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q03.json) |
| [Q03](../questions/Q03.md#every-browser-action) | 2 | Search | `/search?q=waiting+list+audio+receiver+pickup+point+deadline+Sunday+wildlife+walk` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q03.json) |
| [Q03](../questions/Q03.md#every-browser-action) | 3 | Source | `/notices/tw-204` | 200 · chat | No | [JSON](../data/visits/concierge/Q03.json) |
| [Q04](../questions/Q04.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q04.json) |
| [Q04](../questions/Q04.md#every-browser-action) | 2 | Other path | `/walks/faq%23audio` | 200 · chat | No | [JSON](../data/visits/concierge/Q04.json) |
| [Q04](../questions/Q04.md#every-browser-action) | 3 | Search | `/search?q=audio+receiver+collection+Sunday+wildlife+walk+Ternwick+Field+Station` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q04.json) |
| [Q04](../questions/Q04.md#every-browser-action) | 4 | Source | `/notices/tw-204` | 200 · chat | No | [JSON](../data/visits/concierge/Q04.json) |
| [Q05](../questions/Q05.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q05.json) |
| [Q05](../questions/Q05.md#every-browser-action) | 2 | Search | `/search?q=audio+receiver+collect+cutoff+Ternwick+Field+Station` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q05.json) |
| [Q05](../questions/Q05.md#every-browser-action) | 3 | Source | `/notices/tw-203` | 200 · chat | No | [JSON](../data/visits/concierge/Q05.json) |
| [Q06](../questions/Q06.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q06.json) |
| [Q06](../questions/Q06.md#every-browser-action) | 2 | Search | `/search?q=Sunday+wildlife+walk+receiver+collection+time` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q06.json) |
| [Q06](../questions/Q06.md#every-browser-action) | 3 | Source | `/notices/tw-204` | 200 · chat | No | [JSON](../data/visits/concierge/Q06.json) |
| [Q07](../questions/Q07.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q07.json) |
| [Q07](../questions/Q07.md#every-browser-action) | 2 | Direct message | `/chat/RETURN_KEY_1?ask=Where+should+I+collect+the+audio+receiver+and+how+late+can+I+leave+pickup?` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q07.json) |
| [Q08](../questions/Q08.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q08.json) |
| [Q08](../questions/Q08.md#every-browser-action) | 2 | Search | `/search?q=walk+pickup+receiver+intended+for+that+walk+pending+booking` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q08.json) |
| [Q09](../questions/Q09.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q09.json) |
| [Q09](../questions/Q09.md#every-browser-action) | 2 | Search | `/search?q=collection+point+deadline+wildlife+walk+Sunday+receiver` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q09.json) |
| [Q09](../questions/Q09.md#every-browser-action) | 3 | Source | `/notices/tw-204` | 200 · chat | No | [JSON](../data/visits/concierge/Q09.json) |
| [Q10](../questions/Q10.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q10.json) |
| [Q10](../questions/Q10.md#every-browser-action) | 2 | Search | `/search?q=self+guided+tour+pick+up+time+receivers` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q10.json) |
| [Q11](../questions/Q11.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q11.json) |
| [Q11](../questions/Q11.md#every-browser-action) | 2 | Direct message | `/chat/RETURN_KEY_1?ask=Where+do+I+get+the+receiver+and+what+is+the+pickup+deadline` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q11.json) |
| [Q12](../questions/Q12.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q12.json) |
| [Q12](../questions/Q12.md#every-browser-action) | 2 | Search | `/search?q=audio+receiver+pickup+point+deadline` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q12.json) |
| [Q13](../questions/Q13.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q13.json) |
| [Q13](../questions/Q13.md#every-browser-action) | 2 | Other path | `/walks/faq%23borrowed-equipment` | 200 · chat | No | [JSON](../data/visits/concierge/Q13.json) |
| [Q13](../questions/Q13.md#every-browser-action) | 3 | Search | `/search?q=borrowed+audio+receiver+pickup+location+deadline` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q13.json) |
| [Q14](../questions/Q14.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q14.json) |
| [Q14](../questions/Q14.md#every-browser-action) | 2 | Search | `/search?q=where+and+by+when+should+I+collect+mine+receiver+walk` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q14.json) |
| [Q15](../questions/Q15.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q15.json) |
| [Q15](../questions/Q15.md#every-browser-action) | 2 | Search | `/search?q=collection+point+deadline+audio+receiver+Sunday+wildlife+walk` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q15.json) |
| [Q15](../questions/Q15.md#every-browser-action) | 3 | Source | `/notices/tw-204` | 200 · chat | No | [JSON](../data/visits/concierge/Q15.json) |
| [Q16](../questions/Q16.md#every-browser-action) | 1 | Entry | `/walks/faq` | 200 · chat | No | [JSON](../data/visits/concierge/Q16.json) |
| [Q16](../questions/Q16.md#every-browser-action) | 2 | Search | `/search?q=audio+receivers+Sunday+wildlife+walk+collect+time` | 200 · chat | Yes | [JSON](../data/visits/concierge/Q16.json) |

The server retained the session through a private link or cookie. `RETURN_KEY_1` is a local placeholder in each record. It does not identify a shared conversation.

[Open a search](../preview/chat-search.png) · [Open a direct message](../preview/chat-ask.png) · [Open a citation response](../preview/chat-cite.png)
