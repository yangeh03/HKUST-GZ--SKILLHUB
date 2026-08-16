# BPM Form Field Map

All selectors below refer to elements inside the form iframe `iframe[id="ext-77_frm"]` on
`https://eform.hkust-gz.edu.cn/BPM/YZSoft/Forms/Post.aspx?pn=Purchase_and_Reimbursement_of_RBM_Thesis_Project`.

**Hard constraint:** every `<textarea>` has `maxlength="100"`. Every value below is sized to fit. If you must write something longer, abbreviate.

## Section I — Student Particulars

| Selector | Type | Value | Notes |
|----------|------|-------|-------|
| `select#ext-element-2` | select | `<supervisor-slug>` (provided by user) | Project Supervisor — fixed dropdown. To find the slug, see `setup.md` §"Finding your Project Supervisor slug". |
| `input#ext-element-4` | text | `<group-no>` (provided by user) | 8-digit RBM group identifier |
| `input#ext-element-5` | text | `<group-project-title>` (provided by user) | Full title as registered in the RBM project system |

Other Section I fields (Student Name, Student No., Prime Supervisor, Accumulated Purchase Amount) are pre-populated by SSO and disabled. Do not touch them.

## Section II — Project Selection

| Selector | Type | Value | Notes |
|----------|------|-------|-------|
| `input[name="InfoLessTenThousandFlag"][value="Y"]` | radio | check (Yes) | For total under RMB 10,000. |
| `input[name="InfoLessTenThousandFlag"][value="N"]` | radio | check (No) | For total at or above RMB 10,000 — also unlocks justification fields. |
| `input[name="InfoBelongTo"][value="Goods"]` | radio | check | Physical hardware / equipment |
| `input[name="InfoBelongTo"][value="Service"]` | radio | check | Cloud server, API credits, online subscriptions |
| `input[name="InfoBelongTo"][value="Goods-Biochemical"]` | radio | check | Lab reagents, biological materials |

Pick exactly one radio per row.

## Item 1 row (project purchase list)

| Selector | Label | Max length | Template |
|----------|-------|-----------|----------|
| `textarea#ext-element-61` | Purchase Description | 100 | `<Item name> (<key spec>) — <duration>` |
| `textarea#ext-element-62` | Purchase Reason | 100 | One-sentence project justification |
| `textarea#ext-element-63` | Brand/Model | 100 | Vendor + model + key spec |
| `textarea#ext-element-64` | Function | 100 | One-line description of how it serves the research |
| `textarea#ext-element-65` | Usage Frequency | 100 | e.g. `24/7 continuous operation`, `daily`, `weekly`, `one-time` |
| `textarea#ext-element-66` | Placement Location | 100 | Free text — no region required |
| `input#ext-element-67` | Quantity | — | Integer |
| `input#ext-element-68` | Unit Price | — | RMB, integer or 2-decimal |
| `input#ext-element-69` | Total Price | — | **Disabled**, auto-calc qty × unit. Re-trigger if stuck at 0 (see troubleshooting.md) |
| `input#ext-element-16` | Sum Total | — | **Disabled**, auto-sum of all rows |

## Other Document(s)

- `input#ext-element-21` — file upload. User attaches invoice / screenshot manually.

## Pre-Sized content templates by category

For each category below, the four fields that need writing (Description, Reason, Function, Usage Frequency, Placement Location) come pre-shaped to fit `maxlength=100`. Swap in the user's actual item name, brand, etc.

### Category A — `cloud-server` (Tencent Cloud, Aliyun, AWS, GCP, etc.)

```
61: <Vendor> <Product tier> (<key spec, e.g. 4 vCPU, 8 GB RAM, 12 Mbps>) — <duration>
62: Deploy Cloud-Native backend for the <agent name> (LLM and retrieval-augmented
    generation inference) supporting <project / wearable experiments> during the
    MPhil thesis project.
63: <Vendor> <Product tier> — <full model code>
64: LLM inference and retrieval-augmented generation (RAG) serving and long-term
    memory storage for the multimodal agent
65: 24/7 continuous operation
66: <Vendor> (omit region unless required by user)
```

Example filled values for a Tencent Cloud Lighthouse 4 vCPU / 8 GB / 12 Mbps / 15-month / 880 RMB purchase:

```
61: Tencent Cloud Lighthouse (4 vCPU, 8 GB RAM, 12 Mbps bandwidth) — 15-month package
62: Deploy Cloud-Native Brain backend for the Memory-Enhanced Multimodal Agent (LLM and
    retrieval-augmented generation inference) supporting PetSense wearable experiments
    during the MPhil thesis project.
63: Tencent Cloud Lighthouse — S5.4C8G / 12 Mbps
64: LLM inference and retrieval-augmented generation (RAG) serving and long-term memory
    storage for the multimodal agent
65: 24/7 continuous operation
66: Tencent Cloud
67: 1
68: 880
```

### Category B — `api-credits` (OpenAI, Anthropic, Google AI, etc.)

```
61: <Vendor> API credits — <duration>
62: Access frontier LLM APIs (GPT-4 / Claude class) for agent reasoning and evaluation
    experiments in the thesis project.
63: <Vendor> API tier
64: LLM inference for the multimodal agent and evaluation harness
65: Daily, batch jobs 1-3x per week
66: <Vendor> console (cloud-hosted)
```

### Category C — `hardware` (GPU, sensor, dev board, etc.)

```
61: <Item> (<key spec>)
62: <One-sentence thesis justification — what experiments this enables>
63: <Vendor> <Model>
64: <Role in research>
65: Daily use during experiments
66: Lab / Office
```

### Category D — `conference-fee` (registration, workshop)

```
61: <Conference name> registration fee
62: Present thesis-stage results and collect feedback from the <area> research community.
63: <Conference acronym> <year>
64: Conference attendance and result dissemination
65: One-time event
66: <Venue city>
```

### Category E — `other`

For anything that doesn't fit A–D. Use the four textareas as:
- Description: full item name + duration
- Reason: one-sentence justification tied to the thesis
- Brand/Model: vendor + product identifier
- Function: how the item serves the research
- Usage Frequency: realistic cadence
- Placement Location: where the item will physically/logically live

Keep each ≤ 100 chars. The skill should ask the user to draft these rather than guess.

## Server-side validation errors

When the Submit popup shows `Data format error! Value "..." is not a valid "String"`, the offending field is named in the message. Common causes (in order of likelihood):

1. **Field value > 100 chars.** The server enforces `maxlength=100` even though client-side fill silently truncates. Trim and re-fill.
2. **Special characters**: very rarely, characters like `+`, `"`, backslashes can confuse the JSON serializer if not escaped. Try removing them.
3. **Field type mismatch**: if the popup names a field whose expected type is `number`/`date`, you may have written text in a numeric/date field. Re-check field type before refilling.

After fixing, click Submit again. The popup will either disappear (success → page navigates to next state) or reappear with the next error.

For full recovery procedures, see `troubleshooting.md` §6.
