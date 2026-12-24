# Scientific expression and clarity

Scientific writing is not about sounding complicated. It is about communicating
technical information accurately and efficiently. Precision, not complexity.

A corollary that is easy to forget: **formal wording does not add evidence.** A sentence
is only as defensible as the study behind it. Rewriting "it worked well" as "the system
demonstrated efficacy" changes nothing about what you measured.

## What makes a statement clear

A reader should get the intended meaning without guesswork:

- Who or what is being discussed?
- What happened, or what was investigated?
- Under what conditions?
- What evidence supports it?

> The system improved the results after it was changed.

Which system? What changed? Which results? Measured how?

> After the retrieval algorithm was modified, the system achieved higher
> document-retrieval precision on the evaluation dataset.

Use the second only when the evaluation actually demonstrates it.

## Five recurring problems

| Problem | What to look for | Example |
|---|---|---|
| **Wordiness** | redundant phrases, indirect constructions | "was able to achieve an improvement" |
| **Ambiguity** | unclear pronouns, references, sequence | "they" — the models or the researchers? |
| **Informal / subjective** | amazing, really fast, perfect, quite good | "The program was really fast." |
| **Unsupported claims** | claims broader than the evaluation | "the best method for X" |
| **Weak logical connections** | facts listed, relationships unstated | a dataset size with no context |

### Wordiness
> It is important to note that the results of the experiment clearly show that the
> proposed method was able to achieve an improvement in accuracy.

> The results indicate that the proposed method improved accuracy.

Remove introductory throat-clearing. Replace indirect phrasing with a direct verb. Keep
the essential qualifications — conciseness must not delete a condition.

### Ambiguity
> The researchers evaluated the models using the dataset after they were trained.

> After training the models, the researchers evaluated them using the dataset.

Check every pronoun against its antecedent. Make the order of operations explicit.
**A grammatical repair must not change the experimental sequence** — fix the words, not
the facts.

### Subjective language

| Instead of | Write (when supported) |
|---|---|
| The results were amazing. | The results exceeded the baseline performance. |
| The program was really fast. | The program reduced the average execution time. |
| The method worked perfectly. | The method achieved the reported performance under the evaluated conditions. |
| The experiment was a huge success. | The experiment met the specified evaluation criteria. |

These are not interchangeable templates. Use them only when the evidence supports the
stated result.

### Unsupported claims
> This algorithm is the best method for detecting cybersecurity threats.

"Best" implies a comparison across methods, datasets and conditions. One experiment
rarely supports universal superiority.

> The proposed algorithm achieved higher detection accuracy than the two baseline
> methods evaluated in this study.

State the scope of the comparison and the evidence actually collected.

### Weak logical connections
> Machine learning is widely used. Cybersecurity threats are increasing. The proposed
> model uses neural networks. The dataset contains 5,000 samples.

Four true sentences, no argument. A coherent paragraph takes the reader from context to
the study, not from one related sentence to the next.

**A transition word cannot create a logical relationship that does not exist.** Inserting
"furthermore" or "therefore" between unconnected facts makes the gap more obvious, not
less.

## Vocabulary

Academic vocabulary should be accurate, not ornamental. "Use" does not always need to
become "utilize"; "show" does not always need to become "demonstrate".

| General | More precise, in context |
|---|---|
| find objects in images | detect objects in images |
| check the accuracy | evaluate the accuracy |
| make a prediction | generate a prediction |
| make the program faster | reduce execution time |
| find errors in code | identify software defects |

Preserve established technical terms. Replacing a field's standard term with a plainer
synonym makes the paper harder to read, not easier.

## Abbreviations

Declare each one once, at first use in the body, and again separately in the abstract
(the abstract is read on its own). After that, use the short form.

LaTeX can enforce this:

```latex
\usepackage{acronym}
\acrodef{VR}{Virtual Reality}
...
\ac{VR} enables ...   % first use expands, later uses do not
```

Do not stack acronyms. "LPP = LTE Positioning Protocol" helps nobody who does not
already know what LTE is.

## Revision cycle

Write, diagnose, revise, evaluate, reflect. Diagnose before rewriting, so that each change
answers a named problem. After revising, check the new text against the old for meaning,
evidence and technical accuracy. Record the general principle behind each fix and apply
it to the rest of the draft.

## Fluent output can still be wrong

> Original: The model achieved 85% accuracy on the test dataset.
>
> Misleading revision: The model demonstrated outstanding performance and is suitable
> for real-world deployment.

"Outstanding" needs a comparison or a defined standard. "Suitable for deployment" needs
evidence well beyond test accuracy. The original reports a result; the revision asserts
general suitability.

**A more sophisticated sentence is not a more accurate one.** Never accept a revision
because it sounds academic.

## Checklist

| Criterion | Question |
|---|---|
| Clarity | Can the intended meaning be understood easily? |
| Precision | Are the words right for the technical context? |
| Conciseness | Can words be removed without losing meaning? |
| Coherence | Are the ideas connected logically? |
| Accuracy | Does the revision preserve the technical information? |
| Evidence | Are claims supported by the available results? |
| Terminology | Are technical terms correct and consistent? |
| Tone | Is it appropriate for a research paper? |
| Independence | Could you explain and reproduce the improvements yourself? |

## Writing prompts that work

Specify five things. A request missing any of them produces output you cannot evaluate:

| | | Example |
|---|---|---|
| **Context** | the writing situation | "a paragraph from a CS research paper" |
| **Goal** | the objective | "improve scientific clarity" |
| **Criteria** | what counts as good | "precise, concise, logically connected" |
| **Constraints** | what must not change | "preserve terminology, meaning, claims; invent nothing" |
| **Format** | the output shape | "a table: original, problem, explanation, revision" |

Two useful variants:

- **Diagnose-only** — "Identify the problems. Do not rewrite." Gives a list to work from.
- **Comparative** — "Compare my revision with the original. Identify technical
  information lost or claims whose meaning changed." Tests whether a revision is
  genuinely better.

## Outcome, not chronology

Do not narrate what you did in time order: "first we installed the library, then we
normalized the features, finally we ran the simulation." State each step by its purpose
and its outcome:

> Features were normalized to ensure convergence. The simulation ran for 100 iterations,
> enough for the loss to stabilise.

Replace "we plotted X and saw" with the observation and its number.

## Word-level rules

- No contractions. Better still, replace "does not work" with one exact verb: "fails".
- Avoid "very".
- "Significant" is for a tested difference (for example p < .05). Otherwise write
  "substantial".
- "More" needs "than": say more than what, or delete it.
- "Most" needs a counted set. Otherwise write "a frequently used …".
- Write the term in lower case followed by the acronym: "force sensitive resistors (FSR)".
- After "this", put a noun: "This encryption method enhances security."

## When the evidence is not in hand

A vague sentence invites a sharper one. If you do not have the evidence, do not supply
the sharpness. Write the safe revision, which claims less:

> The researchers evaluated three models and compared their performance using the
> selected metric.

It names no winner because none is known. Then list what would have to be known to say
more — metric, comparator, dataset, conditions — and mark uncertain meaning instead of
guessing.

Across a whole draft, find the five most frequent kinds of problem, rank them, and fix by
pattern, not sentence by sentence.

## Wording to question

Read the draft once for wording alone, with this list beside you. None of these is wrong
by itself; each is a question to answer from the evidence.

| Kind | Typical forms | The question |
|---|---|---|
| Subjective | amazing, excellent, impressive, perfectly; very/extremely + adjective; "works well" | What is the measure behind the judgement? |
| Overclaim | the best, state-of-the-art, significantly/dramatically better, always, never, in all cases, the fastest, proves that, guarantees, should be deployed, generalizes to, novel | Does the evaluation cover everything the sentence covers? |
| Weasel | obviously, clearly, trivially, of course, as is well known, straightforward | What is the one-line justification? |
| Stock | plays a crucial role, pivotal, landscape of, in recent years, underscores the importance, paves the way, a testament to, not only … but also, notably, it is worth noting | What is specific to this work? If nothing, delete. |
| Informal | contractions, very, "first we … then we …", "we plotted … and saw" | What was the purpose and the outcome? |
| Wordy | it is important to note that, in order to, due to the fact that, was able to, a number of | Can it go without loss? |
| Vague | some, many, most, several, often, usually, recently, a small number | What is the count and the denominator? |
| Causal | caused, led to, resulted in, because, thanks to; "the model understands" | Does the design support the cause or the mental state? |
| Hedging | may, might, could, appears to, suggests, likely, tends to | Is there one hedge, where the uncertainty is? A paragraph of them hides the result; none at all usually means overclaiming. |

A phrase on this list that the data bear out stays: "the highest latency on every
workload" is a finding when the table shows it.
