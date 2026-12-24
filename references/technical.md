# Technical content

The technical sections exist to convince a reviewer that the core of the paper is
correct and complete. The non-technical sections are for a broad audience; the technical
ones are for the specialist who wants to verify.

Write so that a competent reader with minimal prerequisites can follow. Do not assume
all reviewers are experts in your exact topic — identify the likely misunderstandings
and preempt them.

## Five C's

| | |
|---|---|
| **Clarity** | Write unambiguously. If the same thing can be said many ways, choose the clearest. |
| **Consistency** | Introduce your definitions and notation and use them rigorously. Never one symbol for two things, or two symbols for one thing. |
| **Correctness** | The arguments must be sound. |
| **Completeness** | Prove all claims or provide full evidence. Cover every case. Use an appendix if you run out of space. |
| **Conciseness** | Keep it short, simple and elementary. If the same thing can be said many ways, choose the simplest. |

Clarity and conciseness pull in different directions; when they conflict, clarity wins.

## Mathematics as a language

Mathematics is a way to say things shortly and precisely. Use it where prose would be
ambiguous — not as decoration.

A useful analogy: **a proof is a program whose target is the reader.** Define a concept
before using it. Explain every step. Cover all cases, the way you would handle every
branch. Write a proof roadmap before the details, the way you would sketch pseudocode.

If you cannot rephrase an argument in elementary terms, something is probably off.

If you invent a technique, isolate it, name it, and present it as a result of
independent interest. It is then reusable — by you and by others.

## Elements of a theory

| | |
|---|---|
| **Definitions** | every uncommon or new concept you will use later |
| **Observations** | "obvious" statements that clarify the definitions; may not need proofs |
| **Lemmas** | intermediate results; write them so they can be reused |
| **Theorems** | your main results, stated self-contained, avoiding symbol soup |
| **Corollaries** | immediate consequences, often the conclusive ones |

State theorems so a casual reader can parse them with minimal context. A theorem that
takes a reviewer an hour to read is a theorem that gets a low score.

## Naming and notation

**Plan first.** Outline the proof, list the objects, properties and operations you
actually use, then turn that list into definitions — no more, no fewer.

**Reuse standard language.** If a concept already has a name in the literature, use it.
Prefer widely used terms over home-made jargon.

**Name things so they can be remembered.** Short, mnemonic, defined before use. `dom(x)`
beats `W_x` — a generic symbol defined 120 pages earlier is a symbol the reader will
have to hunt for, and they will resent it.

Keep notation minimal and consistent; reserve letters and avoid collisions. If many
terms appear, add a short notation table.

**Use different symbol classes for different kinds of object** — lower case `d` for a
distance, upper case `P` for a path. Then `d(u,v)` cannot be mistaken for a path.

## Define what is non-obvious

Define what is problem-specific; do not lecture readers on elementary notions.

> Bad: defining "prime number" from scratch, then using `ν_p` without defining it.
>
> Better: "We use standard terminology for primes. For a prime p, the p-adic valuation
> ν_p(n) is the largest integer k ≥ 0 such that p^k divides n."

Producing naive definitions of elementary concepts is worse than omitting them: it
wastes space and signals that the author misjudged the audience.

## Make it mean something

Common failures where the words do not survive inspection:

| Written | Problem |
|---|---|
| "the shortest distance between u and v" | a distance is already the length of a shortest path |
| "consider the shortest path d(u,v)" | multiple shortest paths may exist, and `d(u,v)` is a number |
| "long enough to be assumed infinity" | no mathematical meaning; define a length L or quantify properly |
| "running time is asymptotic to O(n log n)" | `O(...)` is a set; "asymptotic to a set" is not a statement |

**Program variables are not mathematical objects.** A variable `H` inside a recursive
function changes with each call; a mathematical object does not change. If it evolves,
model it as a sequence: "let `H^(i)` be the graph held by `H` at the i-th call".

## Proof style

- **Plan before you write.** Work out the full argument, edge cases included, then draft
  the exposition. Discovering the proof as you write usually ends badly — and it shows.
- Draft a roadmap; mark where the difficulties are.
- Break the argument into steps that are easy to check.
- State lemmas so they are reusable.
- Do not hide delicate points in technical details.
- Keep proofs self-contained. If you quote external results, be precise and exhaustive.
- Do not claim what you cannot prove.

**If a theorem statement is long and tangled, factor it.** Introduce definitions, prove
intermediate results, then state a clean main theorem that cites them.

## Weasel words

*Obviously, clearly, easily, trivially.* If you can justify the claim in one line, do so.
If you cannot, it is not obvious.

Trying to justify an "obvious" claim is also how you find the gaps you had not noticed.
Claims presented as obvious sometimes turn out to be false.

## Do not use heavy machinery for a small job

> **Theorem.** log n! = O(n log n).
>
> **Proof.** Since n! ≤ n^n, log n! ≤ n log n.

versus invoking Ramanujan's asymptotic expansion for the same result.

The elementary proof is better. It is checkable by more readers, it is shorter, and it
does not make the author look like they are decorating. The same applies to any
technical section: use the simplest tool that does the job.

## A note on incentives

Long, heavy computations can look impressive and sometimes win awards; a stronger result
with a short, clean proof is occasionally dismissed as "too simple". That is a real
property of the review system, not a reason to pad your paper. Write the clear version
and make its strength explicit in the framing.

## Small rules that reviewers notice

- Do not start a sentence with a mathematical symbol.
- A fixed constant is not a limit. Write "moves by less than ε, a fixed positive constant",
  not "an ε → 0 distance".
- Every variable in an algorithm listing is defined in the listing or in the text.
- Restate what a symbol means when it is used far from its definition.
