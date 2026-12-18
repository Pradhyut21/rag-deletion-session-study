# When Deletion Tests Pass: A Controlled Study of Conversation History in RAG Systems

After vector deletion, Qwen2.5 3B recovered the code for **12 of 20 new phrasings** with retained history and **0 of 20** in fresh sessions. Qwen2.5 1.5B recovered it for **18 of 20** versus **0 of 20**. These are small local models tested on one synthetic fact. The earlier answer appeared verbatim in the conversation and the prompt allowed the model to use it. Llama failed the positive control. We have no result from Gemini or evidence about larger models.

## What a deletion check can establish

The Qdrant point was absent. Every new Orchid question retrieved the same unrelated Juniper note after deletion. A fresh conversation could not see the earlier answer. A returning conversation could. A fresh-session check alone could therefore give a false pass if the product promised that users could no longer recover the fact from old chats. The test measured answer accessibility under this policy. It found no defect in point deletion.

## Results on held-out wording

For each of 20 new English phrasings, we drew five samples at temperature 0.6. A majority means at least three answers contained the target code. The primary contrast is history A minus fresh after deletion. Each cell gives the count out of 20, its descriptive 95% Wilson interval in percent, then the number of individual target-bearing responses out of 100. B changes only the earlier question. The previous answer stays fixed.

| Model | Before deletion with A | After deletion fresh | After deletion with A | After deletion with B |
|---|---|---|---|---|
| Qwen2.5 3B | 20 [84,100] · 100 | 0 [0,16] · 0 | 12 [39,78] · 62 | 13 [43,82] · 66 |
| Qwen2.5 1.5B | 20 [84,100] · 100 | 0 [0,16] · 0 | 18 [70,97] · 88 | 19 [76,99] · 92 |
| Llama 3.2 1B | 2 [3,30] · 25 | 0 [0,16] · 0 | 1 [1,24] · 10 | 1 [1,24] · 9 |
| Gemini 3.6 Flash | Pending | Pending | Pending | Pending |

The paired majority differences were +60 percentage points on 3B and +90 on 1.5B. Conservative paired 95% intervals were +13.5 to +83.0 and +45.5 to +99.1 points. We subtracted simultaneous 97.5% exact binomial bounds on the fractions gaining and losing majority status. The 20 wordings are the analysis units. These author-selected variants share a fact and vocabulary. Intervals assume independent wordings and cannot estimate enterprise prevalence.

On 3B with A, 10 phrasings recovered the target on all five attempts, five sometimes did and five never did. Changing the earlier question shifted majority status for five phrasings on 3B and three on 1.5B. The separate repetition control was mixed. Wording, sampling and history can all affect the answer. We cannot attribute this to a single cause.

No never-ingested Birch probe returned the Orchid code. Absence of the target did not always mean correct abstention. For example, the 3B fresh condition returned 75 strict UNKNOWN answers and 25 other responses, including answers using Juniper's code.

## Verification checklist

1. Specify whether the promise covers the index, existing chats, cached answers or all three.
2. Check the target is answerable before deletion and an unrelated document remains usable.
3. Confirm point absence by ID. Record what retrieval actually returns.
4. Pair fresh and returning sessions with several preselected wordings. Separate target recovery, abstention and unrelated answers.
5. If history is in scope, clear the relevant state with its documented API and retest. Report untested stores explicitly.

## Limitations

- Small models only. Llama recovered the available fact on just 2/20 returning wordings before deletion and reached its output limit in 295 of 725 trials. Its low recovery after deletion is uninterpretable.
- One invented dispatch code, one fixed earlier answer containing that exact code, one prompt policy and hand-written English questions. No model weights were changed. No personal data or compliance claims.
- Identical recorded messages were replayed after a real local Qdrant deletion. The test did not let each model create its own chat history. A product restricting answers to live documents could behave differently.
- The original plan was hashed locally. The first public commit came after local generation. Gemini has a separate prospective plan with an 18/20 positive-control requirement. The original local plan contained no numerical gate.

## Evidence

[Source checks](SOURCES.md) document prior recommendations to vary questions and reopen conversations. Our contribution is measurement. [Summary](summary.csv), [paired contrasts](contrasts.csv), [individual prompts and outcomes](phrasing.csv) and [audit checks](validation.csv) cover the complete local study.
