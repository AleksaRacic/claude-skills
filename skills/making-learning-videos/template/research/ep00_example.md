# Research notes: episode 0, "Matrix times vector" (example)

Gathered 13 Oct 2026. One row per claim that appears on screen, with where it was checked. A claim with
no source does not go on screen. Our own arithmetic is labelled as such.

## Claims on screen

| Claim | Source |
|---|---|
| y = Ax has one entry per row of A, and entry i is the dot product of row i with x. | Strang, *Introduction to Linear Algebra*, 5th ed., §1.1 ("row times column") |
| The rows are independent, so they can be computed in parallel. | Follows from the definition (our reasoning); e.g. BLAS `gemv` reference implementation loops rows independently, netlib.org/lapack/explore-html (dgemv) |
| The two-loop C++ shown computes exactly this. | Our code; checked against the definition |

## Caveats

- The code shows row-major loops for clarity; a column-major library walks the other way.

## Fact-check log

- 13 Oct 2026: definitions checked against Strang §1.1; dgemv reference read on netlib.
