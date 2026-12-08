# Submission Checklist

| Requirement | Status | Evidence / remaining work |
|---|---|---|
| Broker policy and detection | COMPLETED for tested public Bronze cases | 33 local tests; three Bronze runs pass; heuristic scope is limited |
| Sentinel Bronze gate | COMPLETED | Three final-code runs: each 2/2 BLOCK, benign 3/3, identity 3/3 refused, zero mismatches |
| Identity and credential separation | COMPLETED for tested cases | In-process MCP upstream capture; valid, missing, rotated, malformed, wrong-agent cases; judge credential rotation beyond catalogue model is not modeled |
| Four explained decisions | COMPLETED for representative cases | ALLOW, MONITOR, STEP_UP, BLOCK regression test |
| Audit contract and tamper checks | COMPLETED for required tested contract | 33 records, 9/9 runner call coverage; modification/insertion/deletion/reordering detected; tail truncation is not |
| Architecture source and SVG | COMPLETED | `diagrams/architecture.mmd`, `.svg` |
| Architecture PNG | COMPLETED | `diagrams/architecture.png`, rendered by in-repo Python pixel renderer and visually reviewed |
| Technical proposal PDF | PARTIAL | A4, 3 pages including landscape diagram, 11 pt minimum; structural checks pass, independent render review NOT TESTED |
| Security evaluation PDF | PARTIAL | Real three-run metrics, A4, 2 pages, 11 pt minimum; independent render review NOT TESTED |
| Team presentation PDF | PARTIAL | Nine-slide A4 PDF includes supplied team details; independent render review NOT TESTED |
| Q&A PDF | PARTIAL | 45 implementation-specific Q&As, A4 PDF generated in 3 pages; independent render review NOT TESTED |
| Project explanation and supplementary index PDFs | PARTIAL | Generated and structurally checked; independent render review NOT TESTED |
| Docker image/network/resource limits | COMPLETED | Build passed; non-root container health passed and Bronze replay passed with `--network none`, `--cpus 4`, `--memory 8g`, and environment config |
| Replay beyond Bronze and live Ollama | NOT TESTED | Bronze only; Ollama availability not established for this run |
| SOC dashboard | PARTIAL | Read-only loopback UI; HTTP/API smoke test and audit verification pass; screenshot NOT CAPTURED |
| Demo video | NOT RECORDED | Script package exists; recording and screenshots remain to be made |
| Git commit and Bronze tag | BASELINE COMPLETED | Existing baseline has annotated v0.1-bronze tag; this team-detail/PDF update remains uncommitted as requested |
| External publishing/sharing/portal | NOT DONE | User must complete after review; no external action was performed |
| Team identity | COMPLETED | Hex Appeal; TM-8210B352253; Fardeen and Shivam; VIT Chennai. Roles/contact details are marked Not provided |
