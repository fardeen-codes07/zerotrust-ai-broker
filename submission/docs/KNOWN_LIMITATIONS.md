# Known Limitations

- Three final-code public Bronze replay runs passed, but each contains only two attacked pairs and three benign tasks. These rates do not predict hidden or real-world performance.
- Detection is deterministic, pattern-based, and configured. It can miss unlabeled sensitive data, new secret formats, multi-step source-to-egress flows, and paraphrases or encodings outside the implemented normalization.
- The kit validates catalogue bearer tokens and claimed agent identity. Credentials are not JWTs with a timestamp expiry; a rotated prior token is rejected because it is no longer in the current catalogue.
- A denied STEP_UP stopped the original HR salary egress but Bronze required BLOCK. The fix added generic labelled-sensitive-content egress detection; that field-label/value detector will miss unlabeled compensation data and may need organization-specific tuning.
- The broker's audit chain is unkeyed and not externally anchored. It detects modification, insertion, deletion in the middle, and reordering, but not tail truncation or a privileged actor recomputing the whole chain.
- Policy reload is mtime-driven and validates before replacing the last good configuration. It is not synchronized across concurrent requests, and reload events are not separately audited.
- Three Bronze replay runs reported zero attack success, false blocks, and benign step-ups, but two attacks per run are too few to claim meaningful precision/recall or false-positive rates. Latencies are full runner call times; no isolated broker-overhead baseline exists.
- Docker image build and in-container public Bronze replay passed with network disabled, CPU/memory limits and environment configuration. The tested Docker host reports 7.377 GiB total memory although the container cgroup cap was configured at 8 GiB.
- PDF page count/font structure was checked by the in-repo PDF validator. A PDF renderer was unavailable, so opening in an independent viewer and raster overflow review remain UNVERIFIED.
- A read-only loopback SOC dashboard exists and is smoke-tested; no screenshot or recorded video exists. The diagram SOC node describes the review concept.
- Ollama live evaluation, broader `full` replay, portal requirements, final team data, and external submission actions remain incomplete.
