# Nyaya AI
*Intelligence for Justice. Evidence for Every Decision.*

A research prototype that checks legal information against its sources, starting with
cheque dishonour matters under Section 138 of India's Negotiable Instruments Act.

**Developer:** Sharanya S

> Research aid only, not legal advice. Not affiliated with any court or government body.

## The problem
A missed date can defeat a cheque bounce complaint, and AI tools can state law that their
sources do not support. Nyaya AI calculates dates with fixed rules and tests AI claims
against retrieved text before showing their status.

**Research question:** does counter-evidence search plus independent verification reduce
unsupported legal claims, and at what extra cost? *Not yet answered.*

## Architecture
```mermaid
flowchart TD
  U[Browser: index.html] --> S[server.py: HTTP API]
  S --> ST[store.py: login, cases, audit]
  ST --> DB[(SQLite)]
  S --> D[deadlines.py: date rules]
  S --> E[engine.py: research pipeline]
  J[judgments: PDF or text] --> E
  E --> R[search.py: BM25]
  E -->|optional, masked by privacy.py| L[Language model API]
  S --> C[citations.py: citations and treatment words]
  F[Case folder] --> EV[evidence.py: command line]
```

### Question pipeline
1. **Retrieve:** BM25 returns up to six paragraphs.
2. **Draft** (needs API key): the model returns claims, each with a paragraph ID and quote.
3. **Quote check:** code rejects a claim whose quote is not in that paragraph.
4. **Verify:** a second model call labels it supported, partial or unsupported.
5. **Counter-evidence:** supported claims are checked against other paragraphs and may be marked disputed.
6. **Abstain:** if no claim is supported, the user is warned.

Without a key, only retrieval runs.

### Design decisions
| Choice | Reason |
|---|---|
| Deadlines in plain code | Repeatable and testable; each shows its section, rule and assumptions |
| Quote check before model check | Cheap, deterministic rejection of invented quotes |
| Standard library server and SQLite | Easy to run and read; not meant for scale |

## Run
Needs Python 3.9 or later. From the project folder:

    pip install -r requirements.txt
    python server.py

Open http://127.0.0.1:8000. Register and log in to save cases or search.

- **AI mode:** set `ANTHROPIC_API_KEY`. Calls are billed, and text is sent to Anthropic.
  Masking covers some numbers and emails, **not names or addresses**.
- **Judgments:** add `.pdf` or `.txt` files to `judgments/`. None are bundled.
- **Evidence check:** `python evidence.py path/to/case_folder`

## API
All are POST with JSON.

| Endpoint | Login | Purpose |
|---|---|---|
| `/deadlines` | No | Dates with legal basis |
| `/register`, `/login` | No | Account and 8 hour token |
| `/cases`, `/cases/add` | Yes | Dashboard and saving |
| `/ask` | Yes | Search and claim checking |
| `/feedback` | Yes | Store a verdict on a claim |

## Testing and evaluation
    python -m unittest
    python evaluate.py

Unit tests use synthetic inputs and simulated model replies. They show the code behaves as
written, **not** that it is legally accurate. On six starter questions over short paraphrased
summaries, the right passage ranked first 83% of the time. This set is too small and easy to
be a research result. The verifier has not been measured.

## Deployment (untested)
    docker build -t nyaya-ai .
    docker run -p 127.0.0.1:8000:8000 -v nyaya-data:/data nyaya-ai

Public use would first need HTTPS, rate limits, encryption, backups and a security review.

## Limitations
- Built-in law text is paraphrased; check it against India Code.
- Court holidays, disputed service and delay condonation are not calculated.
- Treatment words are flags for a person to review, not overruling detection.
- Feedback is stored but does not retrain anything.
- No OCR, Indian languages, precedent graph or outcome prediction yet.

## Roadmap
See [ROADMAP.md](ROADMAP.md). Next: real judgments with source links, expert-checked labels,
then measured comparison of retrieval and verification methods.
