# Prior-art positioning (targeted review)

The manuscript gives a specialized finite formulation, not priority claims for inclusion–exclusion, moment duality, CRT independence, or sieve moment methods. The following sources guide the revision; see the bibliography for full references.

- A. Prékopa, Boole-Bonferroni inequalities and linear programming (1988), https://doi.org/10.1287/opre.36.1.145 ; Sharp bounds on probabilities using linear programming (1990), https://doi.org/10.1287/opre.38.2.227 ; E. Boros and A. Prékopa (1989), https://doi.org/10.1287/moor.14.2.317 . Direct antecedents for finite binomial-moment optimization. Galambos and Simonelli (1996), https://link.springer.com/book/9780387947761 , gives wider Bonferroni context.
- Granville and Soundararajan, Sieving and the Erdős–Kac theorem (2007), https://arxiv.org/abs/math/0606039 . Classical sieve moment method and truncation of large prime factors; the paper's fixed-degree and necessary linear-degree obstructions are specialized consequences, not claims of a new general mechanism.
- Franze, Sifting limits for the Lambda-squared Lambda-minus sieve (2011), https://arxiv.org/pdf/1012.3809 , p. 2, Table 1: DHR dimension-two limit 4.266. The comparison is specific to the stated lower-bound sieve regime; it is not a universal impossibility claim.
- Hardy and Littlewood (1923), https://doi.org/10.1007/BF02403921 : conjectural binary asymptotic. The reference mass calibration is conditional on this prediction, not a prime-count theorem. Vaughan, The Hardy–Littlewood Method (1997), and Helfgott, https://arxiv.org/abs/1312.7748 , supply the known ternary context. The ternary asymptotic, rather than unrestricted existence alone, establishes the large-coordinate restriction.
- Green and Tao, https://annals.math.princeton.edu/2010/171-3/p08 : existing affine prime-system framework, excluding binary cases from its finite-complexity approach.
- Oliveira e Silva, Herzog and Pardi, https://doi.org/10.1090/S0025-5718-2013-02787-1 : computational Goldbach context; the present experiments are about certificate losses and not record-setting Goldbach verification.

This review is targeted, not exhaustive. Exact priority for specialized statements has not been established. No MathSciNet or zbMATH exhaustive search is claimed. The DHR constant was directly checked in Franze's table rather than attributed to an unverified page in Opera de Cribro. The suggested Poisson real-zero threshold was not imported into the Poisson-binomial or localized model.


## v17 targeted identifier and link audit — 29 November 2026

All ten pre-existing URLs/DOIs were attempted and their bibliographic identities checked against the sources below. This is a metadata and relevance check, not a full-text verification of every theorem or exhaustive priority search. A failed resolver fetch is not evidence that a DOI is invalid.

| Reference | Result and supporting record |
|---|---|
| Prékopa (1988), 36:145–162 | DOI resolver unavailable in this session; [INFORMS publisher page](https://pubsonline.informs.org/doi/abs/10.1287/opre.36.1.145) and [RePEc record](https://ideas.repec.org/a/inm/oropre/v36y1988i1p145-162.html) confirm the identifier and metadata. |
| Prékopa (1990), 38:227–239 | DOI resolver unavailable; [INFORMS publisher page](https://pubsonline.informs.org/doi/10.1287/opre.38.2.227) confirms identifier and metadata. Abstract explicitly treats LP probability bounds. |
| Boros and Prékopa (1989), 14:317–342 | DOI resolved to [INFORMS publisher page](https://pubsonline.informs.org/doi/10.1287/moor.14.2.317); matching title and authors. |
| Galambos and Simonelli (1996) | Springer book URL opened; title, authors, year and ISBN match; publisher description confirms inclusion–exclusion context. |
| Granville and Soundararajan (2007) | arXiv URL opened; 2006 preprint title, authors and abstract match; abstract confirms sieve moment method. Journal/book chapter pagination not independently checked. |
| Franze (2011), 131:1962–1982 | PDF opened and p. 2, Table 1 visually rechecked: DHR dimension two = 4.266. [arXiv record](https://arxiv.org/abs/1012.3809) and [journal record](https://www.sciencedirect.com/science/article/pii/S0022314X11001260) confirm title and publication; journal DOI 10.1016/j.jnt.2011.04.008. |
| Hardy and Littlewood (1923), 44:1–70 | DOI resolver and Crossref fetch unavailable; [bibliographic record](https://www.scienceopen.com/document?vid=eebe3e44-3506-4d05-a7b9-ae542d21d590) and [AMS citation](https://doi.org/10.1090/mcom/3501) corroborate identifier and title. Primary text not independently inspected. |
| Helfgott (2013) | arXiv URL opened; title, author and abstract match. This confirms ternary Goldbach existence context, not a new verification of the large-coordinate asymptotic argument. |
| Green and Tao (2010), 171:1753–1850 | Annals URL opened; title, authors, pages and abstract match, explicitly excluding binary cases. DOI 10.4007/annals.2010.171.1753. |
| Oliveira e Silva, Herzog and Pardi (2014), 83:2033–2060 | DOI resolver returned 403; [AMS issue record](https://doi.org/10.1090/mcom/2014-83-288) and [bibliographic record](https://www.scilit.com/publications/a2cf3d41a78cc0bae5fad180b78c7d7a) confirm DOI and metadata. |

Vaughan's second edition (1997) was also corroborated on [Cambridge University Press](https://www.cambridge.org/core/books/the-hardy-littlewood-method/5B45E102D5AFAD6FADDD66E4B510E7FA). No new mathematical conclusion follows from this audit. Other references in the manuscript outside the scope of PRIOR_ART.md, including the baseline and earlier Zenodo records, were not audited in this pass. Direct resolution of the four inaccessible DOI URLs remains unconfirmed.

## v18 analytical extension

The new depth-tail bound is an elementary specialization of divisor sums, exponential moments, and the classical odd Bonferroni identity. The higher-rung corollary uses Vaughan, *The Hardy–Littlewood Method*, second edition (1997), Theorem 3.4 (ternary asymptotic), and the prime number theorem. The binary almost-all corollary uses Theorem 3.7, p. 36, of the same book (weighted binary representation mean-square theorem). Theorem 3.7 was checked in the searchable text of the second edition (https://djvu.online/file/y04IjoKF754hT); publisher metadata: https://www.cambridge.org/core/books/the-hardy-littlewood-method/5B45E102D5AFAD6FADDD66E4B510E7FA . The new result concerns certificate performance at the full cutoff; it does not claim a new prime-distribution theorem. The 1975 Montgomery–Vaughan existence exceptional-set theorem does not by itself supply the quantitative lower bound needed for the same log-log degree and a power-saving certificate exceptional set. Priority for the particular specialization is unestablished. No exhaustive new literature audit was performed.
