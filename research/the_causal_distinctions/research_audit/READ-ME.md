# Causal Mathematics | Audited manuscripts

This edition contains thirteen independent papers totaling 397 pages. See AUDIT.md for changes, source coverage, verification results and remaining gaps. Each numbered TeX file contains the complete article text, mathematical environments, tables and preamble. Papers 08 and 09 also use PNG figures in the associated folders. No article imports an earlier PDF or requires the OneDrive or GitHub checkout. The earlier 603-page reader is a different edition.

## Source map

| Paper | Source lineage and editorial decisions |
|---|---|
| 01 Logic | PCL foundation v1.4, Parts I–XVI. The indexed zero-divisor amendment appears at the point of division and again in the treatment of indexed reports, with distinct purposes. Section 54 incorporates the contextual series v2.0 multijoin theorem and finite controls. The analytic application in Part XVII is developed once in 06. |
| 02 Algebra | PCA v0.4. The construction tuple, partial operation, comparison hierarchy, preservation and collapse, fibers, operation tables, powers, impulse gates and active boundary are developed around the same question of recoverability. One general division identity covers the seven-unit example. |
| 03 Measure | Primitive Measure revised June 11, hinge construction v0.8 and shell construction v0.14. The measurement argument precedes the boundary count, sector ambiguity, perimeter and area bounds. The numerical tables retain the earlier finite checks. |
| 04 Triangles | PRTA v0.4 and the geometric index law in Section 2 of v1.0. Shell capacity is proved before it is used. The paper treats order, ownership, rooted joins, irregular regions and the calculator application separately. The old coordinate shortcut is retained as a negative control. |
| 05 Contact | CIM repository, minimal indexing v2.8 and absence propagation v1.7. The common principle is completeness of the evidence domain. The moving triangle system and finite issuance example have different assumptions. The independent sweep concerns only the former. |
| 06 Zero | Constructive Zero v5, PCL Part XVII and scalar sufficiency Part XVIII. The source evaluations lead to the reflection and scalar tests. The paper distinguishes the conditional closure theorem from the classical zero problem. |
| 07 CIM | The December 7 GitHub Volume 1 master supersedes the overlapping October draft. A finite continuation example qualifies the breakup table. Geometric admissibility, driven branch selection and autonomous closure are separated. The retained observations are distinguished from their earlier mechanisms. |
| 08 Physical models | June 2025 Volume 1 and the April 2026 proton paper, read with the revised force balance. The action variation, sign and unit checks audit the original formulas. Original astronomical and simulation graphics accompany the tests. |
| 09 Interference | Scalar response, piecewise waveform, May slit simulation and June coincidence reconstruction. The detector and timing comparisons carry their original figures. The equations appear where they enter the argument. |
| 10 Hardware | Weighted NAND event cell and the register, routing and instruction portions of the processor proposal. The timing model, netlist, layout variations and instruction trace share one notation for electrical load and stored carry. |
| 11 Runtime | Early speedup report, compiler evaluations and five local witness studies. The formatter and retention controls have distinct baselines. The cost and peak tables separate measured process counters from calculated payloads. |
| 12 Learning | CausalGPT through milestone 020. The paper follows a report through admission, correction, mechanism checks, retry limits and persistence. Versioned source identifiers appear in the article. |
| 13 Economy | Good Economy Agent v0 code and evaluation materials. The economic argument separates scoring, authorization, settlement and financing. Hypothetical transactions are examples only. |

The source register in sources.json records manuscript names and hashes from the prior source inventory and identifies additional research records. The old page selections describe the input inventory only. The headings in contents.json point to pages in this integrated edition. Some original editable sources were unavailable through OneDrive, including the PRTA v0.4 manuscript. Those portions were reconstructed from readable primary documents. Historical wording, duplicate proof attempts, software paths and superseded presentations have been edited. Cryptanalysis is excluded. This edition does not certify that every earlier statement or repository branch is represented.

## Building and checking the LaTeX package

Extract the whole archive and work in its root. Run pdfLaTeX three times per paper to settle contents, labels and links. The following PowerShell loop uses an installed TeX distribution.

    foreach ($article in Get-ChildItem -Filter '??-*.tex') {
        foreach ($pass in 1..3) {
            pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error $article.Name
            if ($LASTEXITCODE -ne 0) { throw $article.Name }
        }
    }

Run the seven check_*.py files in Python 3. The optional high-precision test in check_foundations.py uses mpmath 1.3.0. The other scripts require only the standard library. The runtime measurements contain the numerical arm summaries and paired observations. Empty I/O or CPU fields mean that the driver did not supply the counter. The timing check reanalyzes archived measurements. No timing run, external settlement, astronomical fit or complete historical simulation suite was performed for this edition.
