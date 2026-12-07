# Security policy

## Reporting a vulnerability

Report it privately: open the repository's **Security** tab and choose **Report a vulnerability**
([direct link](https://github.com/FarukValjevac/pq-readiness/security/advisories/new)). Please do not open a public
issue for it.

Include what you found, the pq-readiness version (`pq-readiness --version`), and the steps, the domain or the file
that triggers it. You will get a first answer within a week. Once a fix is released, the advisory is published with
credit to you, unless you prefer otherwise.

## What counts

pq-readiness connects to the domains you check, reads files in the folder you scan, writes reports to its output
folder and, only with `--plan`, sends the inventory to the model endpoint you configure. Problems in those areas
count, for example:

- a server or a scanned file that makes pq-readiness crash, hang or use unbounded memory;
- reading or writing files outside the scanned folder and the output folder;
- key material, secrets or source code ending up in a report, the CBOM, SARIF or the `--plan` request (only
  metadata such as algorithm, size and file location may appear there);
- network access to anything other than the checked domains and the configured model endpoint;
- a vulnerable dependency that pq-readiness actually calls.

A wrong verdict, a missed finding or a wrong deadline is not a vulnerability. Use the
[bug report](https://github.com/FarukValjevac/pq-readiness/issues/new?template=bug.yml) or the
[wrong deadline form](https://github.com/FarukValjevac/pq-readiness/issues/new?template=wrong-deadline.yml).

## Supported versions

Fixes go into the latest release. Older releases get no separate fixes; update to the latest one.
