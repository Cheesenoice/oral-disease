# How DentalSelfie retrieves and cites evidence

[Full Vietnamese technical report](07_RAG_DENTALSELFIE_VI.md) · [User walkthrough](08_FEATURES_EN.md) · [Android integration](../clinic-system/android-app/README.md)

This English edition covers the implemented retrieval algorithm, privacy boundary and verification steps. Read the Vietnamese edition for the illustrated walkthrough. A detector score belongs to a region, an evidence score belongs to a retrieved passage, and an area number refers to a rectangle in the displayed photograph. None of these is a tooth number or a calibrated disease probability.

## Architecture

```mermaid
flowchart TD
 A[Saved scan and question] --> B[Identify topic and area on device]
 B --> C[Score 33 evidence cards]
 C --> D[Keep up to six cards]
 D --> E[Send permitted context to online LLM]
 E --> F[Check card IDs and assemble reply]
 F --> G[Evidence view and offline PDF summaries]
 F --> H[Encrypted role-specific history]
```

The [knowledge library](../web-demo/src/dental-library.ts) defines bilingual phrases, original summaries, stable card IDs and source metadata. Fourteen references cover caries, calculus, gingival findings, crowding, spacing and escalation. One reference can support several cards. The bundled PDFs are bilingual reading summaries. Consult the linked original for the full context.

## Selection and scoring

The [retriever](../web-demo/src/chat-evidence.ts) folds case, accents and punctuation before matching phrases at word boundaries. An explicitly named topic has priority, followed by a requested area. A request to list marked findings uses the image context. Otherwise the previous topic, current focus and detected labels provide fallbacks in that order.

For an eligible ordinary card the score is **1 + 3 × W**, where W counts words across matched dictionary phrases. Each matching dictionary entry contributes once. A two-word match yields 7 points. Repeating the same phrase in the question does not multiply the score. A card outside the active topics is dropped. The urgent card receives 100 on a warning match and is otherwise dropped.

After sorting, the algorithm reserves urgent evidence and the highest ranked card per active topic, then fills remaining slots up to six. A document inherits the maximum score of its chosen cards. The longest bar corresponds to the largest document score in that turn. Its width is relative to other retrieved sources. These weights were chosen manually. There are no embeddings, vector database, BM25 or learned relevance scores.

## What leaves the device

Opening a scan or the chat sheet does not send a question. Submitting the first question sends a JPEG of up to 1,280 pixels on its long edge, detector information, the question and selected context to the configured online model. A retry after a failed first analysis can resend the image. Later questions reuse the saved analysis and recent context. Use synthetic or approved images and explain this boundary before the demonstration.

Android uses Keystore-backed encryption for the credential and for saved chats. Histories are scoped to the role and scan. Up to 40 turns are kept. Recent context sent for generation can include the last ten turns plus a rolling summary and image memory. A summary can lose information, and an early visual mistake can persist.

## Reading a reply

The UI resolves cited identifiers against the local library. An accepted identifier identifies a stored passage. A valid identifier alone cannot establish whether the generated interpretation is correct. Tap the underlined evidence to inspect the summary and original source. The Evidence panel reports scanned and eligible cards, selected matches and local retrieval time. That timing excludes online generation.

## Reproduce the software checks

From the repository root with Node 24 and the web dependencies installed, run `node --test web-demo/tests/chat.test.ts`. The [tests](../web-demo/tests/chat.test.ts) exercise routing, source grouping, emergency priority, reference handling and conversation state. On a device, ask about one area, open Evidence, follow a citation, reopen the case and ask a follow-up. Repeat in a different role to check history isolation.

A passing test suite measures software behavior. A future retrieval study needs independently judged English and Vietnamese questions, held-out intents, relevance labels, recall at six and citation support checks. There is no measured clinical accuracy for the chat component.

## Reference register

| Offline summary | Original reference | Year | Cards |
|---|---|---:|---:|
| [decay](../web-demo/public/readings/decay.pdf) | [NIDCR · Tooth Decay](https://www.nidcr.nih.gov/health-info/tooth-decay) | 2025 | 4 |
| [ada](../web-demo/public/readings/ada.pdf) | [Evidence-based clinical practice guideline on nonrestorative treatments for carious lesions: A report from the American Dental Association](https://pubmed.ncbi.nlm.nih.gov/30261951/) | 2018 | 1 |
| [delphi](../web-demo/public/readings/delphi.pdf) | [When to intervene in the caries process? An expert Delphi consensus statement](https://pubmed.ncbi.nlm.nih.gov/31444695/) | 2019 | 2 |
| [tartar](../web-demo/public/readings/tartar.pdf) | [Cleveland Clinic · Tartar](https://my.clevelandclinic.org/health/diseases/25102-tartar) | 2023 | 3 |
| [mineral](../web-demo/public/readings/mineral.pdf) | [Dental calculus: the calcified biofilm and its role in disease development](https://pubmed.ncbi.nlm.nih.gov/29194797/) | 2018 | 1 |
| [polish](../web-demo/public/readings/polish.pdf) | [Routine scale and polish for periodontal health in adults](https://pubmed.ncbi.nlm.nih.gov/30590875/) | 2018 | 1 |
| [gum](../web-demo/public/readings/gum.pdf) | [NIDCR · Periodontal (Gum) Disease](https://www.nidcr.nih.gov/health-info/gum-disease) | 2026 | 5 |
| [probe](../web-demo/public/readings/probe.pdf) | [Periodontal health and gingival diseases and conditions on an intact and a reduced periodontium: Consensus report of workgroup 1 of the 2017 World Workshop on the Classification of Periodontal and Peri-Implant Diseases and Conditions](https://pubmed.ncbi.nlm.nih.gov/29926944/) | 2018 | 2 |
| [crowded](../web-demo/public/readings/crowded.pdf) | [Orthodontic treatment for crowded teeth in children](https://pubmed.ncbi.nlm.nih.gov/34970995/) | 2021 | 4 |
| [braces](../web-demo/public/readings/braces.pdf) | [NHS · Braces](https://www.nhs.uk/conditions/orthodontics/) | 2026 | 3 |
| [middle](../web-demo/public/readings/middle.pdf) | [The midline diastema: a review of its etiology and treatment](https://pubmed.ncbi.nlm.nih.gov/7617490/) | 1995 | 1 |
| [frenum](../web-demo/public/readings/frenum.pdf) | [Association between superior labial frenum and maxillary midline diastema - a systematic review](https://pubmed.ncbi.nlm.nih.gov/35248905/) | 2022 | 2 |
| [gap](../web-demo/public/readings/gap.pdf) | [Cleveland Clinic · Diastema](https://my.clevelandclinic.org/health/diseases/23477-diastema) | 2026 | 3 |
| [abscess](../web-demo/public/readings/abscess.pdf) | [NHS · Dental abscess](https://www.nhs.uk/conditions/dental-abscess/) | 2026 | 1 |
