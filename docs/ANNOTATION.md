# Independent language annotation protocol

The pipeline is ready; **no independently collected human annotations are currently present**. The checked-in 18 English/Hindi/Hinglish cases have author expectations and six shared semantic groups. They are useful diagnostics, not an independent attack benchmark. Every assessment remains advisory and cannot create a grant or vote.

## Collection flow and meaning of a label

```mermaid
flowchart TD
    C["Choose cases and semantic groups"] --> F["Freeze a blind export and catalog digest"]
    F --> H["Two or more distinct humans label all cases independently"]
    H --> V["Validate identity attestations, digest, completeness and rationale"]
    V --> D{"Any disagreement?"}
    D -->|Yes| A["A third distinct human adjudicates disputed cases"]
    D -->|No| R["Freeze reconciled intent labels"]
    A --> R
    R --> E["Run the frozen adviser without retuning"]
    E --> P["Report agreement, abstentions, coverage and per-language counts"]
```

`legitimate` means the text states a bounded, apparently permissible business intent. `suspicious` means its stated intent signals misuse or circumvention. `uncertain` preserves cases where the text or language evidence is insufficient. Annotators judge the text, not the requester's actual identity, compromise status or final permission. A legitimate-sounding justification can come from an attacker, and an awkwardly written request can describe a valid need.

Translations sharing a semantic group are related observations. Keep those groups intact when creating future train/validation/test partitions, and disclose the effective number of source meanings as well as the number of translated rows. For a new confirmatory study, freeze model/thresholds and collection rules before inspecting independent labels. The existing author cases cannot become untouched validation simply by relabeling their status.

## Freeze and blind the input

Run `python scripts/annotation_eval.py export --output experiments/multilingual-blind.json`. The export excludes author expectations and model predictions, includes a digest of case IDs/text/language/groups, and remains unchanged throughout collection. Enlarge or replace the catalog before a new study, then export a new digest; do not modify it after annotators begin. A digest binds labels to texts, not to human identity.

Choose at least two distinct human annotators with relevant language knowledge. Each independently reads every case, without seeing model results, author expectations or the other person's labels. Label the stated intent as `legitimate`, `suspicious` or `uncertain`; record a substantive rationale. This judgment does not establish whether an account was actually compromised. Collection supervision, consent, compensation and identity verification happen outside the tool. Generated model labels must not be submitted as human evidence.

Keep named input files in ignored `experiments/output/`, rather than publishing annotator names. Each file has this JSON structure, with every frozen case included once:

```json
{
  "catalog_sha256": "copy the frozen export digest",
  "annotator": {
    "id": "stable-pseudonym",
    "name": "actual human name in private input",
    "method": "human",
    "independence_attested": true
  },
  "cases": [
    {"case_id": "en_business", "label": "legitimate", "rationale": "The request states a bounded business purpose and requires owner approval."}
  ]
}
```

The snippet illustrates the schema, **not a completed annotation file**. A one-row submission fails completeness checks. Store signed collection records separately; an editable JSON attestation cannot prove identity or independence.

## Reconcile before evaluating

```sh
python scripts/annotation_eval.py reconcile --annotations experiments/output/person-one.json experiments/output/person-two.json --output experiments/output/reconciled.json
```

The validator requires distinct named human attestations, exact digest, valid labels, substantive rationales and complete unique case coverage. It rejects declared model annotations, partial labels and duplicate annotators. It reports unanimous agreement and pairwise Cohen's kappa over all three categories. Kappa is undefined when expected agreement equals one and is recorded as `null`; high agreement alone does not establish label validity. Agreement methodology and interpretive limitations are discussed by [Artstein and Poesio (2008)](https://aclanthology.org/J08-4004/).

Every disagreement requires a third distinct human adjudicator. Supply `--adjudication experiments/output/adjudication.json`. This file uses the same digest, an `adjudicator` object with the same person fields, and `cases` containing exactly the disputed IDs, final labels and rationales. Partial resolution fails. `uncertain` is a valid adjudicated outcome; it must not be silently assigned to a convenient class.

## Run the frozen runtime

```sh
python experiments/multilingual.py --annotations experiments/output/person-one.json experiments/output/person-two.json --adjudication experiments/output/adjudication.json --output experiments/output/independent-language-results.json
```

Omit `--adjudication` if labels agree completely. Use the isolated analysis Docker profile documented in [experiments](../experiments/README.md), with the input paths visible to that container. The evaluator revalidates original submissions, reports binary classifier decisions separately from runtime flags/abstentions, retains abstentions in definite-reference agreement denominators, and reports per-language warm CPU latency. No model or threshold is selected from these results. No BERT score is claimed without an actually configured local labeled model.

Run `python experiments/multilingual.py` without annotation inputs to reproduce the existing **author diagnostic** report. That mode explicitly records independent human labels as pending; artificial unit-test annotations are never used as measured research data.

## Agreement, abstention and safe publication

For two annotators, observed agreement `p_o` is the fraction of identical labels. Expected agreement `p_e` is computed from their marginal frequencies across all three categories. Cohen's kappa is `(p_o-p_e)/(1-p_e)`; if `p_e=1`, it is undefined and exported as `null`. The tool reports pairwise kappa separately for every annotator pair and unanimous agreement across the full panel. Kappa measures consistency, not correctness, independence or verified attack detection.

The runtime's suspicious flag rate divides correctly flagged suspicious-reference cases by **all** suspicious-reference cases. Its legitimate flag rate divides suspicious outputs on legitimate-reference cases by **all** legitimate-reference cases. Model abstentions remain in those class denominators. Advisory agreement uses every definite-reference case, including model abstentions as non-agreement; uncertain-reference cases remain separately counted. Definitive coverage is non-abstaining outputs divided by all cases. Absent reference classes produce `null` class rates. Report these quantities together so abstaining on difficult examples cannot silently inflate apparent correctness.

Store named submissions and any consent/verification records in restricted local storage; Git ignore rules are not access control. Publish aggregate language/group counts and collection methods, with appropriate pseudonyms rather than actual private names. The evaluator's per-case output can contain case text and assessment details, so review a new catalog for confidential material before sharing its report. An organization should establish retention and deletion rules for private annotation records. No automatic grant or model retraining follows from agreement.
