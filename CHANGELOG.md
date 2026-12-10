# Changelog

## [1.11.0](https://github.com/FarukValjevac/pq-readiness/compare/v1.10.0...v1.11.0) (2026-12-10)


### Features

* add --baseline and --write-baseline to the repo command ([6aeb8ce](https://github.com/FarukValjevac/pq-readiness/commit/6aeb8ce07086f6d034eb802223f8b3f0457a3bc3))
* add --cbom to the domain and repo commands ([e2b8185](https://github.com/FarukValjevac/pq-readiness/commit/e2b81852ef2e06421a60d93f247c5eef91f61ac7))
* add --horizon to the domain command ([19ea28b](https://github.com/FarukValjevac/pq-readiness/commit/19ea28b77814dd816834be517b9fbfe9aca1d4a4))
* add --plan to the repo command ([aee7f81](https://github.com/FarukValjevac/pq-readiness/commit/aee7f81f1dc8efb550ac039a45772457cc317a4e))
* add --sarif to the repo command ([e6eed86](https://github.com/FarukValjevac/pq-readiness/commit/e6eed86cb2a01f6ddee6c427f9e40c5fb2c657c1))
* add a catalogue of crypto libraries and their post-quantum status ([e496ecb](https://github.com/FarukValjevac/pq-readiness/commit/e496ecb1a5d30f96968f689c1eb6387316c01982))
* add a composite GitHub Action that scans and writes SARIF ([a5d1092](https://github.com/FarukValjevac/pq-readiness/commit/a5d10922eb680e184c890a22b521152e7ade7564))
* add a data file of published post-quantum deadlines ([9d7caf6](https://github.com/FarukValjevac/pq-readiness/commit/9d7caf61ca8db54c04304d6096bec1fff89bdb6b))
* add a rule for classical SSH keys ([e9dcf56](https://github.com/FarukValjevac/pq-readiness/commit/e9dcf56c4ffd3ac243aea2ec88e08d3e0f9066e6))
* add purl and runtime_id to the joint report JSON ([#213](https://github.com/FarukValjevac/pq-readiness/issues/213)) ([8e44978](https://github.com/FarukValjevac/pq-readiness/commit/8e449781eb48d16bd238b3ff602cd2886e593878))
* add rules for RSA and ECDSA signed JWTs ([ded8020](https://github.com/FarukValjevac/pq-readiness/commit/ded80208262195931f6d245a7a08748c299a053a))
* add rules for RSA, ECDSA and classical key exchange in code ([ff7bb6c](https://github.com/FarukValjevac/pq-readiness/commit/ff7bb6c8f1aee4679c3cdc73f7dbe02b0798ce95))
* add rules for TLS group and protocol settings ([ca1fc63](https://github.com/FarukValjevac/pq-readiness/commit/ca1fc63bf1cdbd2935760cb996aa0fecf8ed13bf))
* add styling helpers and --no-color for terminal output ([#238](https://github.com/FarukValjevac/pq-readiness/issues/238)) ([3bca858](https://github.com/FarukValjevac/pq-readiness/commit/3bca8586b0d2e2a21cc1df5635df3e49661c06a3))
* add the repo command ([d7f521a](https://github.com/FarukValjevac/pq-readiness/commit/d7f521a869aa3d7b0c2476d400a554c8b11a2d9e))
* analyse certificate key types, curves, signatures and expiry ([44504b6](https://github.com/FarukValjevac/pq-readiness/commit/44504b6ca817cfdb4cb88e93c2204fb2c80f3586))
* analyse the certificate chain of each domain ([#26](https://github.com/FarukValjevac/pq-readiness/issues/26)) ([0c2d620](https://github.com/FarukValjevac/pq-readiness/commit/0c2d6206056d0592f9876289debd0cc7d5d57186)), closes [#4](https://github.com/FarukValjevac/pq-readiness/issues/4)
* append a coverage note to plans that miss or invent items ([c1c6353](https://github.com/FarukValjevac/pq-readiness/commit/c1c6353ef501e9c5c388dc3699c2dba169304b75))
* assess each domain as ready, partly ready or not ready ([92773f6](https://github.com/FarukValjevac/pq-readiness/commit/92773f6ad8bc0e81b0a3c37a319156d51df99840))
* baseline so pull requests fail only on new findings ([#35](https://github.com/FarukValjevac/pq-readiness/issues/35)) ([c4424e9](https://github.com/FarukValjevac/pq-readiness/commit/c4424e9a8c770cb16634d6cabd407c9e798858ab)), closes [#16](https://github.com/FarukValjevac/pq-readiness/issues/16)
* broaden the library catalogue with sources and a review date ([#79](https://github.com/FarukValjevac/pq-readiness/issues/79)) ([daa6c1e](https://github.com/FarukValjevac/pq-readiness/commit/daa6c1ee3ff24199068c897e6d0b460f15da1575))
* build a CycloneDX 1.6 CBOM from findings, libraries and domains ([3863d58](https://github.com/FarukValjevac/pq-readiness/commit/3863d5870501d8fce266b79d9c80eca3eb3d33bd))
* build SARIF 2.1.0 results for code findings and libraries ([9ca55e9](https://github.com/FarukValjevac/pq-readiness/commit/9ca55e97c9130a716f40aaca4680968ac1cc777b))
* built-in rules for JWT, keys, TLS settings and SSH ([#29](https://github.com/FarukValjevac/pq-readiness/issues/29)) ([3fea1d0](https://github.com/FarukValjevac/pq-readiness/commit/3fea1d022f2d9bd056545cdec2eb0847c99a9325)), closes [#8](https://github.com/FarukValjevac/pq-readiness/issues/8)
* capture the certificate chain in both probe paths ([11419e0](https://github.com/FarukValjevac/pq-readiness/commit/11419e0b0d21f19c6b809a4e100107ee6a290b6b))
* check key-exchange lists for a hybrid with a fallback ([#83](https://github.com/FarukValjevac/pq-readiness/issues/83)) ([6d83b74](https://github.com/FarukValjevac/pq-readiness/commit/6d83b74bea30f583e92cbedc706c8f8b32a88b94))
* check many domains from a hosts file ([#120](https://github.com/FarukValjevac/pq-readiness/issues/120)) ([c95fab4](https://github.com/FarukValjevac/pq-readiness/commit/c95fab4b28b21e6551e429256c1cc783e56f0dfb))
* check runtime and platform versions for ML-KEM support ([#80](https://github.com/FarukValjevac/pq-readiness/issues/80)) ([607c584](https://github.com/FarukValjevac/pq-readiness/commit/607c5849cffd9f89ddda6ab6f1617438d01f7f32))
* check that a plan only cites real inventory items and covers high ones ([64aebe8](https://github.com/FarukValjevac/pq-readiness/commit/64aebe86322b6025a4cbcb9a30f9eea821f6c30d))
* check that migration plans are grounded in the inventory ([#38](https://github.com/FarukValjevac/pq-readiness/issues/38)) ([459d03f](https://github.com/FarukValjevac/pq-readiness/commit/459d03ff4fbb66145d26a1051c6973509fcca336)), closes [#19](https://github.com/FarukValjevac/pq-readiness/issues/19)
* classify TLS key-exchange groups and parse host targets ([f82ab00](https://github.com/FarukValjevac/pq-readiness/commit/f82ab00a285f844633cab9f82a2b5c42160cfea3))
* collect every run in a dated folder with PQ_READINESS_OUT ([c6f2732](https://github.com/FarukValjevac/pq-readiness/commit/c6f27325d5df0b6281ba66f49abd04c229e0fda7))
* collect every run in a dated subfolder of PQ_READINESS_OUT ([5ece9ad](https://github.com/FarukValjevac/pq-readiness/commit/5ece9ad0a953bb72519f9cc2e132a506401378a1))
* crypto agility section in the report and CBOM ([#84](https://github.com/FarukValjevac/pq-readiness/issues/84)) ([45e542a](https://github.com/FarukValjevac/pq-readiness/commit/45e542a223d9528023256f532049ceb3324859de))
* deadline data and matching for certificates and code ([#53](https://github.com/FarukValjevac/pq-readiness/issues/53)) ([38d6724](https://github.com/FarukValjevac/pq-readiness/commit/38d67241cf908398302878710d9d6aedf372189c)), closes [#51](https://github.com/FarukValjevac/pq-readiness/issues/51)
* exclude input for the GitHub Action ([#188](https://github.com/FarukValjevac/pq-readiness/issues/188)) ([47f39b0](https://github.com/FarukValjevac/pq-readiness/commit/47f39b07b80c45f371be632d246cd3e4aa25124d))
* fall back to openssl s_client when Python lacks group support ([a65404e](https://github.com/FarukValjevac/pq-readiness/commit/a65404e5b5e741ecdd54447642e8b63432094e14))
* find key and certificate files and read their algorithm ([#74](https://github.com/FarukValjevac/pq-readiness/issues/74)) ([4d0baa3](https://github.com/FarukValjevac/pq-readiness/commit/4d0baa3e5ef74327fd46410abb3dc6a1a796e6fe))
* find RSA and EC key generation in PHP ([#196](https://github.com/FarukValjevac/pq-readiness/issues/196)) ([95e3892](https://github.com/FarukValjevac/pq-readiness/commit/95e3892e837876c94994ae8951f0152328a1c573))
* find RSA and EC key generation in Ruby ([#195](https://github.com/FarukValjevac/pq-readiness/issues/195)) ([cbc68d4](https://github.com/FarukValjevac/pq-readiness/commit/cbc68d44ebc71caf529c01ecafed7f1aeacdee63))
* find Rust key generation in the key rules ([#218](https://github.com/FarukValjevac/pq-readiness/issues/218)) ([0c31f44](https://github.com/FarukValjevac/pq-readiness/commit/0c31f44d4fb167f63533267a3502545c5b63e927))
* fingerprint findings and read and write a baseline file ([fa7a7b4](https://github.com/FarukValjevac/pq-readiness/commit/fa7a7b405db81c1ddab7f1ca24c41264fcbd7acd))
* generate a migration plan from the inventory with an OpenAI-compatible model ([a20f2cf](https://github.com/FarukValjevac/pq-readiness/commit/a20f2cf8f23825b745fdc16e5b07e0fc000558e9))
* GitHub Action that scans a repository and writes SARIF ([#34](https://github.com/FarukValjevac/pq-readiness/issues/34)) ([89e2956](https://github.com/FarukValjevac/pq-readiness/commit/89e2956b8d57be646d2b998c7a0006943f0ed053)), closes [#15](https://github.com/FarukValjevac/pq-readiness/issues/15)
* group repo findings by urgency and show the fix for each ([1d6a8d9](https://github.com/FarukValjevac/pq-readiness/commit/1d6a8d976c96f121129fb3c4f82f6bb3e2069fc1))
* key and certificate inventory in reports, CBOM, SARIF and baseline ([#77](https://github.com/FarukValjevac/pq-readiness/issues/77)) ([d5cd12b](https://github.com/FarukValjevac/pq-readiness/commit/d5cd12bb81d180736e0c41a6334941770dbbfcc9))
* leave paths out of a scan with --exclude ([#187](https://github.com/FarukValjevac/pq-readiness/issues/187)) ([ab21607](https://github.com/FarukValjevac/pq-readiness/commit/ab216077bf76daa380736722caced74db664465b))
* list crypto libraries in the repo command ([68d2b7f](https://github.com/FarukValjevac/pq-readiness/commit/68d2b7f94b82100a1685f70e1986e8981890ca7e))
* list each certificate of the chain in the domain output ([113bdf2](https://github.com/FarukValjevac/pq-readiness/commit/113bdf21daf42be01f2ce1a90b65572d1918cb37))
* load and validate YAML rule files ([dea3f90](https://github.com/FarukValjevac/pq-readiness/commit/dea3f904f048b391123c13e5efc17a3073b19e63))
* mark findings as hard-coded or configurable ([#82](https://github.com/FarukValjevac/pq-readiness/issues/82)) ([7227355](https://github.com/FarukValjevac/pq-readiness/commit/72273554f532168c4377d45d445308de1c10023e))
* Markdown report for codebases with the same layout as domains ([#45](https://github.com/FarukValjevac/pq-readiness/issues/45)) ([1f52a1c](https://github.com/FarukValjevac/pq-readiness/commit/1f52a1c960c198fe22169e4c6a14ddfbb5646f7e)), closes [#42](https://github.com/FarukValjevac/pq-readiness/issues/42)
* match deadlines against certificates and code algorithms ([8cd03a3](https://github.com/FarukValjevac/pq-readiness/commit/8cd03a367b1a06d73be4f345eb6b441725cb39c6))
* merge pull request [#73](https://github.com/FarukValjevac/pq-readiness/issues/73) from FarukValjevac/72-us-12-01-output-folder-env ([c6f2732](https://github.com/FarukValjevac/pq-readiness/commit/c6f27325d5df0b6281ba66f49abd04c229e0fda7))
* migration plan from the inventory with a local or OpenAI-compatible model ([#37](https://github.com/FarukValjevac/pq-readiness/issues/37)) ([406210d](https://github.com/FarukValjevac/pq-readiness/commit/406210d21e09cf2a0e4f52c923f016aa2d55e8d7)), closes [#18](https://github.com/FarukValjevac/pq-readiness/issues/18)
* name the repository in the joint report JSON ([#181](https://github.com/FarukValjevac/pq-readiness/issues/181)) ([c34e756](https://github.com/FarukValjevac/pq-readiness/commit/c34e75638587f8932745baf8b28608d995eb93d1))
* pass a baseline file through the action ([706423b](https://github.com/FarukValjevac/pq-readiness/commit/706423b8cb68121f108080b8a7aa0b27e58bf31f))
* print one line per domain from pq-readiness domain ([bb11af1](https://github.com/FarukValjevac/pq-readiness/commit/bb11af11b9fe41c148f59aa2746bff0470a40d3f))
* probe the TLS handshake with Python 3.15 ssl, post-quantum groups first ([c8baf47](https://github.com/FarukValjevac/pq-readiness/commit/c8baf4763a9d52ff6e1a3ef7e4820921bab9f31b))
* probe TLS version and key-exchange group with post-quantum detection ([#25](https://github.com/FarukValjevac/pq-readiness/issues/25)) ([ade4b0c](https://github.com/FarukValjevac/pq-readiness/commit/ade4b0ce7a09495120c9434dde4fccaf262ae989)), closes [#3](https://github.com/FarukValjevac/pq-readiness/issues/3)
* put generated files into a reports folder that ignores itself ([c13a1f3](https://github.com/FarukValjevac/pq-readiness/commit/c13a1f3fe0420757d143b511942ede187c010092))
* rank findings by post-quantum urgency ([bcccddb](https://github.com/FarukValjevac/pq-readiness/commit/bcccddbf61380fa9ec2ec1811d1af82c6788a5e6))
* rank repo findings by urgency with a fix for each ([#33](https://github.com/FarukValjevac/pq-readiness/issues/33)) ([53d1109](https://github.com/FarukValjevac/pq-readiness/commit/53d1109f6292de701ce947e5cdaa66372eb9f6b4)), closes [#13](https://github.com/FarukValjevac/pq-readiness/issues/13)
* read crypto libraries from npm, Python, Maven and NuGet lockfiles ([4b5e4e7](https://github.com/FarukValjevac/pq-readiness/commit/4b5e4e7d9663f738d6dafe22b9ec0ef3e83e180f))
* read Go, Rust, pnpm, Yarn and Gradle lockfiles ([#78](https://github.com/FarukValjevac/pq-readiness/issues/78)) ([cf6a96f](https://github.com/FarukValjevac/pq-readiness/commit/cf6a96f7c18bf995c770b701fc2c343b65026e49))
* read PHP's composer.lock ([#197](https://github.com/FarukValjevac/pq-readiness/issues/197)) ([03333cc](https://github.com/FarukValjevac/pq-readiness/commit/03333cc4df9085a87f417585ef0fd5907a04f059))
* read Ruby's Gemfile.lock ([#198](https://github.com/FarukValjevac/pq-readiness/issues/198)) ([a9186f2](https://github.com/FarukValjevac/pq-readiness/commit/a9186f2d80116746d795502fc8599ddeb0ff0d33))
* render the repo results as Markdown with the domain report's layout ([414ad03](https://github.com/FarukValjevac/pq-readiness/commit/414ad0385dd58e389af569ba304a70c400729c37))
* report a verdict per domain, in the terminal and as Markdown ([#27](https://github.com/FarukValjevac/pq-readiness/issues/27)) ([eb07791](https://github.com/FarukValjevac/pq-readiness/commit/eb077914d62f89b5989c608b725c2920107e3b0d)), closes [#5](https://github.com/FarukValjevac/pq-readiness/issues/5)
* report crypto libraries and their post-quantum status from lockfiles ([#30](https://github.com/FarukValjevac/pq-readiness/issues/30)) ([a138cc1](https://github.com/FarukValjevac/pq-readiness/commit/a138cc17389b93e07c5fc5b9208e315f9690295d)), closes [#9](https://github.com/FarukValjevac/pq-readiness/issues/9)
* report deadlines per domain and add the ready-but-action-needed verdict ([bfc8cea](https://github.com/FarukValjevac/pq-readiness/commit/bfc8ceab7846491796c5bdca82f73edf7e5de18c))
* rule format and line scanner for codebases ([#28](https://github.com/FarukValjevac/pq-readiness/issues/28)) ([8d438bb](https://github.com/FarukValjevac/pq-readiness/commit/8d438bb30f522f1b2ef7bae2a3b1951229b45338)), closes [#7](https://github.com/FarukValjevac/pq-readiness/issues/7)
* rules for code-signing keys and SSH key settings ([#76](https://github.com/FarukValjevac/pq-readiness/issues/76)) ([c3bb9ca](https://github.com/FarukValjevac/pq-readiness/commit/c3bb9ca66443b2dbbae72e05046c60e5f03e918f))
* rules for long-lived and non-expiring tokens ([#75](https://github.com/FarukValjevac/pq-readiness/issues/75)) ([3e78bed](https://github.com/FarukValjevac/pq-readiness/commit/3e78bed91549937c18a73332825cdd95de5b1e0d))
* scan text files line by line, skipping dependencies and binaries ([518a414](https://github.com/FarukValjevac/pq-readiness/commit/518a414e78fdb54425abbf8c98909aa37d2c5463))
* set the default output folder with PQ_READINESS_OUT ([de0bb2a](https://github.com/FarukValjevac/pq-readiness/commit/de0bb2a4c05fa687160103107672ea0f5b6337f7))
* set up the Python project, CLI skeleton and CI ([#24](https://github.com/FarukValjevac/pq-readiness/issues/24)) ([f6da53c](https://github.com/FarukValjevac/pq-readiness/commit/f6da53cd582eea91ab2a0990c6813cca6fbf4d9c)), closes [#2](https://github.com/FarukValjevac/pq-readiness/issues/2)
* show deadlines under code findings and exit 1 when action is needed ([c297d5e](https://github.com/FarukValjevac/pq-readiness/commit/c297d5ecff47d349b5de49c9a301cfda9f094626))
* show upcoming deadlines and a ready-but-action-needed verdict ([#54](https://github.com/FarukValjevac/pq-readiness/issues/54)) ([495c974](https://github.com/FarukValjevac/pq-readiness/commit/495c974c612e4a3380fe540e25784c0f1d2a7aea)), closes [#51](https://github.com/FarukValjevac/pq-readiness/issues/51)
* show when each deadline was last verified ([#191](https://github.com/FarukValjevac/pq-readiness/issues/191)) ([6e2d227](https://github.com/FarukValjevac/pq-readiness/commit/6e2d227a6628f6bd5e987cc77d66ba6d3dd7d392))
* upgrade advice and runtimes in reports, SARIF and the plan ([#81](https://github.com/FarukValjevac/pq-readiness/issues/81)) ([6b95477](https://github.com/FarukValjevac/pq-readiness/commit/6b9547792751fbd0c5ed7a43ffa11e04a20f16a2))
* use endoflife.date ids for runtime_id ([#215](https://github.com/FarukValjevac/pq-readiness/issues/215)) ([f50af2e](https://github.com/FarukValjevac/pq-readiness/commit/f50af2e36ed05e50298cea34a4a4e2b9682b2775))
* version the deadline file and add last_verified and kind ([#110](https://github.com/FarukValjevac/pq-readiness/issues/110)) ([38e0c4a](https://github.com/FarukValjevac/pq-readiness/commit/38e0c4a83ae25c535ed8a9fe0e666c650bd52803))
* write a CycloneDX 1.6 CBOM ([#31](https://github.com/FarukValjevac/pq-readiness/issues/31)) ([a44456f](https://github.com/FarukValjevac/pq-readiness/commit/a44456f773b8f649f601f0b665e2faf44332378d)), closes [#11](https://github.com/FarukValjevac/pq-readiness/issues/11)
* write all generated files into a self-ignoring reports folder ([#46](https://github.com/FarukValjevac/pq-readiness/issues/46)) ([e896fc8](https://github.com/FarukValjevac/pq-readiness/commit/e896fc87e856b2e65ec226c3797a36901a709173)), closes [#43](https://github.com/FarukValjevac/pq-readiness/issues/43)
* write domain results as JSON for the joint report ([#119](https://github.com/FarukValjevac/pq-readiness/issues/119)) ([746056f](https://github.com/FarukValjevac/pq-readiness/commit/746056f0372f8eec345ef06c43efa96f73ce075d))
* write every report into the reports folder, flags without a value use default names ([b09eb0b](https://github.com/FarukValjevac/pq-readiness/commit/b09eb0b5d39d0df465de5e5a039a307b03ef4451))
* write repo results as JSON for the joint report ([#118](https://github.com/FarukValjevac/pq-readiness/issues/118)) ([584d96a](https://github.com/FarukValjevac/pq-readiness/commit/584d96a9e90fe530a8264fd29b6d56c9525fb423))
* write SARIF 2.1.0 for GitHub code scanning ([#32](https://github.com/FarukValjevac/pq-readiness/issues/32)) ([89895b3](https://github.com/FarukValjevac/pq-readiness/commit/89895b3b7f46e0d6b03c8371967e03095d8ef108)), closes [#12](https://github.com/FarukValjevac/pq-readiness/issues/12)
* write the domain report as Markdown with --markdown ([15624bd](https://github.com/FarukValjevac/pq-readiness/commit/15624bd6b172cd7757b80a441c88447d72b326e1))


### Bug Fixes

* create the folder of an explicit output path ([#237](https://github.com/FarukValjevac/pq-readiness/issues/237)) ([2c03800](https://github.com/FarukValjevac/pq-readiness/commit/2c038000d25c5e9f93e51965c7ecc73c0a462a96))
* do not report certificate validity as token lifetime ([#194](https://github.com/FarukValjevac/pq-readiness/issues/194)) ([1d2af21](https://github.com/FarukValjevac/pq-readiness/commit/1d2af21c27384800e85d91f1d9834e950bd05b62))
* quote library notes so commas don't cut them off ([49d6a15](https://github.com/FarukValjevac/pq-readiness/commit/49d6a15375b0d060cccb51a994ee64130a73c2e3))
* report only OpenSSH private keys as SSH keys ([#193](https://github.com/FarukValjevac/pq-readiness/issues/193)) ([40cb34e](https://github.com/FarukValjevac/pq-readiness/commit/40cb34e3a593cf30a759879586ba9fb2a0b607ff))
* update the NIST deadlines to the final IR 8547 ([#109](https://github.com/FarukValjevac/pq-readiness/issues/109)) ([d4ab32e](https://github.com/FarukValjevac/pq-readiness/commit/d4ab32ea26b24a98b1523c84c2d55cf1ae516f22))


### Documentation

* add AGENTS.md for coding agents ([#100](https://github.com/FarukValjevac/pq-readiness/issues/100)) ([841ec7e](https://github.com/FarukValjevac/pq-readiness/commit/841ec7e836af1888cf4cc09f06f83dc322c113f3))
* add CONTRIBUTING.md, SECURITY.md and the CI badge ([#96](https://github.com/FarukValjevac/pq-readiness/issues/96)) ([d1c816b](https://github.com/FarukValjevac/pq-readiness/commit/d1c816b7fd31d9c51b5122649c8ecd6cffe86754))
* add deadlines to the changelog ([cc57dd2](https://github.com/FarukValjevac/pq-readiness/commit/cc57dd25e4fdd192154f4e366dec99ee8c647c05))
* add decisions, interfaces and the plan to the repository ([#138](https://github.com/FarukValjevac/pq-readiness/issues/138)) ([187a7e1](https://github.com/FarukValjevac/pq-readiness/commit/187a7e106080c152572ed65b7857bc71c8c0070a))
* add the changelog for 0.1.0 ([85e2f19](https://github.com/FarukValjevac/pq-readiness/commit/85e2f196deed05ecf2fbe4ba6679d18274ad7c37))
* add the deadline axis and the new measurement to the approach ([81293d6](https://github.com/FarukValjevac/pq-readiness/commit/81293d63056ba8eda089843aa43c2b70006acc3e))
* add the minimum complete product (v1.0) to the plan ([#170](https://github.com/FarukValjevac/pq-readiness/issues/170)) ([a4a916c](https://github.com/FarukValjevac/pq-readiness/commit/a4a916c709bd4f329d64103133d3337c06e94707))
* add the pull request template shared with stackexpiry ([#124](https://github.com/FarukValjevac/pq-readiness/issues/124)) ([d12ae3c](https://github.com/FarukValjevac/pq-readiness/commit/d12ae3c09167db9f2b342970f89b5fd0231f8cb3))
* add the repository field to the joint report format ([#180](https://github.com/FarukValjevac/pq-readiness/issues/180)) ([e4db7cb](https://github.com/FarukValjevac/pq-readiness/commit/e4db7cbc0a32c99c212fbc86b76aa409a409a3ec))
* allow only squash merge ([#220](https://github.com/FarukValjevac/pq-readiness/issues/220)) ([db9892a](https://github.com/FarukValjevac/pq-readiness/commit/db9892a7d92ab3881a5d9a0a037e6115d0a64aa4))
* describe stackexpiry's items and new enum values ([#204](https://github.com/FarukValjevac/pq-readiness/issues/204)) ([1822cc1](https://github.com/FarukValjevac/pq-readiness/commit/1822cc17fd1c4c2f8f8106b85dea998d40409e9c))
* describe the domain command ([664ce7e](https://github.com/FarukValjevac/pq-readiness/commit/664ce7e22f5ec463d529abe57d174b7887326cd3))
* describe the method, classification, validation and limits ([e13eb56](https://github.com/FarukValjevac/pq-readiness/commit/e13eb5684e3ef2c44a6e08427dc8c3efd1ec258d))
* describe the plan coverage check ([18518dd](https://github.com/FarukValjevac/pq-readiness/commit/18518dd5fc67a232717b8b185f762256f4e47c6a))
* describe the repo command ([eed859f](https://github.com/FarukValjevac/pq-readiness/commit/eed859f52c05ee70317b723ade215d071ceb94cb))
* explain how to add a deadline ([#112](https://github.com/FarukValjevac/pq-readiness/issues/112)) ([a5a8927](https://github.com/FarukValjevac/pq-readiness/commit/a5a89273547c99fb4031cf2a0549006919e7aeb7))
* explain how to take an issue in CONTRIBUTING ([#131](https://github.com/FarukValjevac/pq-readiness/issues/131)) ([172bd99](https://github.com/FarukValjevac/pq-readiness/commit/172bd99ae4afdaf7c41d8cb9b1078eedca35b8f3))
* explain the baseline workflow ([35ab7bf](https://github.com/FarukValjevac/pq-readiness/commit/35ab7bf4b6534c72c5aa0c5c0291eaf490f7a94a))
* explain the migration plan and its settings ([1b4a776](https://github.com/FarukValjevac/pq-readiness/commit/1b4a7761c6f70859291a6537107226d607c936d2))
* explain the urgency order of repo findings ([865b638](https://github.com/FarukValjevac/pq-readiness/commit/865b638ded84e47ac1f4b74e0b09413253b31509))
* explain today's exposure vs upcoming deadlines in the README ([2408154](https://github.com/FarukValjevac/pq-readiness/commit/2408154673b27817c54786edc44169cd51928482))
* explain usage step by step, from install to the reports folder ([b4dd7c7](https://github.com/FarukValjevac/pq-readiness/commit/b4dd7c79f5659a5800de884ac9afbd7262abbcdd))
* explain verdicts, the Markdown report and exit codes ([33e14c8](https://github.com/FarukValjevac/pq-readiness/commit/33e14c8f19dec59a40094ad2fcda4d70f681163d))
* finish a taken issue within 12 hours ([#186](https://github.com/FarukValjevac/pq-readiness/issues/186)) ([16ce4f3](https://github.com/FarukValjevac/pq-readiness/commit/16ce4f3a38cdec7ab99cbfefecbc528e990c90ed))
* horizon option and two time horizons in the docs ([#55](https://github.com/FarukValjevac/pq-readiness/issues/55)) ([7100b10](https://github.com/FarukValjevac/pq-readiness/commit/7100b10b86ea6c6283f2b3142825e6fb239cdf72)), closes [#52](https://github.com/FarukValjevac/pq-readiness/issues/52)
* install from PyPI and release by tag ([#144](https://github.com/FarukValjevac/pq-readiness/issues/144)) ([d3407a3](https://github.com/FarukValjevac/pq-readiness/commit/d3407a3ccef21787e7161648e66fb97f4feb0bfb))
* install table and command overview in the README ([#149](https://github.com/FarukValjevac/pq-readiness/issues/149)) ([274ae47](https://github.com/FarukValjevac/pq-readiness/commit/274ae47adb5b3046369746433f33c99f85d53a7b))
* install with Homebrew ([#173](https://github.com/FarukValjevac/pq-readiness/issues/173)) ([a58e906](https://github.com/FarukValjevac/pq-readiness/commit/a58e906c1cfc947c4990372538ef502d410d67f3))
* keep publishing to the Marketplace a manual step ([#249](https://github.com/FarukValjevac/pq-readiness/issues/249)) ([28e7a57](https://github.com/FarukValjevac/pq-readiness/commit/28e7a570fdbf3cc6b0a625affb9e959fa49828d0))
* keep the examples identical to real output ([1d568b0](https://github.com/FarukValjevac/pq-readiness/commit/1d568b0468d9520442533f536c657f0f0675c4a5))
* label contributor issues contributions welcome ([#222](https://github.com/FarukValjevac/pq-readiness/issues/222)) ([c5223c4](https://github.com/FarukValjevac/pq-readiness/commit/c5223c4ca3b945ee04418494a385768a9a2f1f99))
* link the GitHub Marketplace listing ([#211](https://github.com/FarukValjevac/pq-readiness/issues/211)) ([8dc2473](https://github.com/FarukValjevac/pq-readiness/commit/8dc2473ce3a0bbbaefa29da1a705b56eef02481e))
* link the joint example workflow ([#184](https://github.com/FarukValjevac/pq-readiness/issues/184)) ([268bc16](https://github.com/FarukValjevac/pq-readiness/commit/268bc16347270cbcf49fb2ee7fd2ce765844a5a2))
* make a comment enough to take an issue ([#133](https://github.com/FarukValjevac/pq-readiness/issues/133)) ([c0bc9c1](https://github.com/FarukValjevac/pq-readiness/commit/c0bc9c1aa5fe93b85d4f9e7416d92945152f9338))
* mention the CBOM output ([3d8abe7](https://github.com/FarukValjevac/pq-readiness/commit/3d8abe7aea31b7658ce51d0307da4f9f6c5f2441))
* mention the certificate chain in the domain command ([2684bb1](https://github.com/FarukValjevac/pq-readiness/commit/2684bb1ad986819a2b796bb7ae96e977675a746d))
* mention the SARIF output ([1baeafc](https://github.com/FarukValjevac/pq-readiness/commit/1baeafc68802b225e9562efc57fc6356ffefe5ba))
* merge release pull requests without review or workflow approval ([#255](https://github.com/FarukValjevac/pq-readiness/issues/255)) ([437c635](https://github.com/FarukValjevac/pq-readiness/commit/437c6359893a670b6de0fad5986f1cb9f1e9a632))
* never expose a secret ([#176](https://github.com/FarukValjevac/pq-readiness/issues/176)) ([51ceb2f](https://github.com/FarukValjevac/pq-readiness/commit/51ceb2f3b24ff212dcd3937f0d4d81dc44d5e679))
* number the advanced usage steps ([c941864](https://github.com/FarukValjevac/pq-readiness/commit/c9418648bd76e3b6bbbe5722b5f74a994154e68d))
* point CLAUDE.md to AGENTS.md ([#102](https://github.com/FarukValjevac/pq-readiness/issues/102)) ([0c4c1e3](https://github.com/FarukValjevac/pq-readiness/commit/0c4c1e30b43834ec537360f30c6aa34e6f66a35a))
* point the install and action examples to v0.2.0 ([289b5b1](https://github.com/FarukValjevac/pq-readiness/commit/289b5b1e0516b0d2405e1b34a70c8ebd932d54df))
* point the install examples to v0.3.0 ([9211312](https://github.com/FarukValjevac/pq-readiness/commit/9211312fabdb4c3ffa645aacf4cb558bf1a99b6e))
* point the install examples to v1.1.0 ([#85](https://github.com/FarukValjevac/pq-readiness/issues/85)) ([a61c6c9](https://github.com/FarukValjevac/pq-readiness/commit/a61c6c9c1f4393102768a1a9e55b5378c4d926b3))
* point the README to stackexpiry ([#91](https://github.com/FarukValjevac/pq-readiness/issues/91)) ([5de7fd5](https://github.com/FarukValjevac/pq-readiness/commit/5de7fd56528ad58bfb3b04b7a5a36c540ae39c1d))
* README with how to use and a write-up of the approach ([#39](https://github.com/FarukValjevac/pq-readiness/issues/39)) ([c6c39c1](https://github.com/FarukValjevac/pq-readiness/commit/c6c39c1b06baed2b935fa83161980b326b615aa6)), closes [#21](https://github.com/FarukValjevac/pq-readiness/issues/21)
* record that only the maintainer pushes release tags ([#147](https://github.com/FarukValjevac/pq-readiness/issues/147)) ([74ff1c6](https://github.com/FarukValjevac/pq-readiness/commit/74ff1c61d2730c2759fe11dd20183e6486089711))
* record the test on three public repositories ([#179](https://github.com/FarukValjevac/pq-readiness/issues/179)) ([336bdd8](https://github.com/FarukValjevac/pq-readiness/commit/336bdd8809b29f2449a207785b841a8678a4a36a))
* rewrite the README with a clear how-to-use section ([fecca3a](https://github.com/FarukValjevac/pq-readiness/commit/fecca3aa414fc5b5e5c3a26d102ca65019e7cb93))
* show how to use the GitHub Action ([fc32926](https://github.com/FarukValjevac/pq-readiness/commit/fc32926f38d6b6aec6562a915121cd1ebc2d2d47))
* simplify taking an issue to a comment ([#135](https://github.com/FarukValjevac/pq-readiness/issues/135)) ([856696f](https://github.com/FarukValjevac/pq-readiness/commit/856696fb07f25e44ceca0e209d2512c08172be73))
* step-by-step usage in the README ([#47](https://github.com/FarukValjevac/pq-readiness/issues/47)) ([db3a4e6](https://github.com/FarukValjevac/pq-readiness/commit/db3a4e65661c37fb076cf7ce0fe1427deacb3fbf)), closes [#44](https://github.com/FarukValjevac/pq-readiness/issues/44)
* tag only the merged version commit ([#202](https://github.com/FarukValjevac/pq-readiness/issues/202)) ([175f292](https://github.com/FarukValjevac/pq-readiness/commit/175f29229bb20eb94e6a6e5cee39d81af911b12e))
* update the reproducibility commands and the changelog ([109f4fa](https://github.com/FarukValjevac/pq-readiness/commit/109f4fa72e3f4617fad3bbd8cf4590a4c9723772))

## [1.10.0](https://github.com/FarukValjevac/pq-readiness/compare/v1.9.1...v1.10.0) (2026-12-10)


### Features

* add --baseline and --write-baseline to the repo command ([6aeb8ce](https://github.com/FarukValjevac/pq-readiness/commit/6aeb8ce07086f6d034eb802223f8b3f0457a3bc3))
* add --cbom to the domain and repo commands ([e2b8185](https://github.com/FarukValjevac/pq-readiness/commit/e2b81852ef2e06421a60d93f247c5eef91f61ac7))
* add --horizon to the domain command ([19ea28b](https://github.com/FarukValjevac/pq-readiness/commit/19ea28b77814dd816834be517b9fbfe9aca1d4a4))
* add --plan to the repo command ([aee7f81](https://github.com/FarukValjevac/pq-readiness/commit/aee7f81f1dc8efb550ac039a45772457cc317a4e))
* add --sarif to the repo command ([e6eed86](https://github.com/FarukValjevac/pq-readiness/commit/e6eed86cb2a01f6ddee6c427f9e40c5fb2c657c1))
* add a catalogue of crypto libraries and their post-quantum status ([e496ecb](https://github.com/FarukValjevac/pq-readiness/commit/e496ecb1a5d30f96968f689c1eb6387316c01982))
* add a composite GitHub Action that scans and writes SARIF ([a5d1092](https://github.com/FarukValjevac/pq-readiness/commit/a5d10922eb680e184c890a22b521152e7ade7564))
* add a data file of published post-quantum deadlines ([9d7caf6](https://github.com/FarukValjevac/pq-readiness/commit/9d7caf61ca8db54c04304d6096bec1fff89bdb6b))
* add a rule for classical SSH keys ([e9dcf56](https://github.com/FarukValjevac/pq-readiness/commit/e9dcf56c4ffd3ac243aea2ec88e08d3e0f9066e6))
* add purl and runtime_id to the joint report JSON ([#213](https://github.com/FarukValjevac/pq-readiness/issues/213)) ([8e44978](https://github.com/FarukValjevac/pq-readiness/commit/8e449781eb48d16bd238b3ff602cd2886e593878))
* add rules for RSA and ECDSA signed JWTs ([ded8020](https://github.com/FarukValjevac/pq-readiness/commit/ded80208262195931f6d245a7a08748c299a053a))
* add rules for RSA, ECDSA and classical key exchange in code ([ff7bb6c](https://github.com/FarukValjevac/pq-readiness/commit/ff7bb6c8f1aee4679c3cdc73f7dbe02b0798ce95))
* add rules for TLS group and protocol settings ([ca1fc63](https://github.com/FarukValjevac/pq-readiness/commit/ca1fc63bf1cdbd2935760cb996aa0fecf8ed13bf))
* add styling helpers and --no-color for terminal output ([#238](https://github.com/FarukValjevac/pq-readiness/issues/238)) ([3bca858](https://github.com/FarukValjevac/pq-readiness/commit/3bca8586b0d2e2a21cc1df5635df3e49661c06a3))
* add the repo command ([d7f521a](https://github.com/FarukValjevac/pq-readiness/commit/d7f521a869aa3d7b0c2476d400a554c8b11a2d9e))
* analyse certificate key types, curves, signatures and expiry ([44504b6](https://github.com/FarukValjevac/pq-readiness/commit/44504b6ca817cfdb4cb88e93c2204fb2c80f3586))
* analyse the certificate chain of each domain ([#26](https://github.com/FarukValjevac/pq-readiness/issues/26)) ([0c2d620](https://github.com/FarukValjevac/pq-readiness/commit/0c2d6206056d0592f9876289debd0cc7d5d57186)), closes [#4](https://github.com/FarukValjevac/pq-readiness/issues/4)
* append a coverage note to plans that miss or invent items ([c1c6353](https://github.com/FarukValjevac/pq-readiness/commit/c1c6353ef501e9c5c388dc3699c2dba169304b75))
* assess each domain as ready, partly ready or not ready ([92773f6](https://github.com/FarukValjevac/pq-readiness/commit/92773f6ad8bc0e81b0a3c37a319156d51df99840))
* baseline so pull requests fail only on new findings ([#35](https://github.com/FarukValjevac/pq-readiness/issues/35)) ([c4424e9](https://github.com/FarukValjevac/pq-readiness/commit/c4424e9a8c770cb16634d6cabd407c9e798858ab)), closes [#16](https://github.com/FarukValjevac/pq-readiness/issues/16)
* broaden the library catalogue with sources and a review date ([#79](https://github.com/FarukValjevac/pq-readiness/issues/79)) ([daa6c1e](https://github.com/FarukValjevac/pq-readiness/commit/daa6c1ee3ff24199068c897e6d0b460f15da1575))
* build a CycloneDX 1.6 CBOM from findings, libraries and domains ([3863d58](https://github.com/FarukValjevac/pq-readiness/commit/3863d5870501d8fce266b79d9c80eca3eb3d33bd))
* build SARIF 2.1.0 results for code findings and libraries ([9ca55e9](https://github.com/FarukValjevac/pq-readiness/commit/9ca55e97c9130a716f40aaca4680968ac1cc777b))
* built-in rules for JWT, keys, TLS settings and SSH ([#29](https://github.com/FarukValjevac/pq-readiness/issues/29)) ([3fea1d0](https://github.com/FarukValjevac/pq-readiness/commit/3fea1d022f2d9bd056545cdec2eb0847c99a9325)), closes [#8](https://github.com/FarukValjevac/pq-readiness/issues/8)
* capture the certificate chain in both probe paths ([11419e0](https://github.com/FarukValjevac/pq-readiness/commit/11419e0b0d21f19c6b809a4e100107ee6a290b6b))
* check key-exchange lists for a hybrid with a fallback ([#83](https://github.com/FarukValjevac/pq-readiness/issues/83)) ([6d83b74](https://github.com/FarukValjevac/pq-readiness/commit/6d83b74bea30f583e92cbedc706c8f8b32a88b94))
* check many domains from a hosts file ([#120](https://github.com/FarukValjevac/pq-readiness/issues/120)) ([c95fab4](https://github.com/FarukValjevac/pq-readiness/commit/c95fab4b28b21e6551e429256c1cc783e56f0dfb))
* check runtime and platform versions for ML-KEM support ([#80](https://github.com/FarukValjevac/pq-readiness/issues/80)) ([607c584](https://github.com/FarukValjevac/pq-readiness/commit/607c5849cffd9f89ddda6ab6f1617438d01f7f32))
* check that a plan only cites real inventory items and covers high ones ([64aebe8](https://github.com/FarukValjevac/pq-readiness/commit/64aebe86322b6025a4cbcb9a30f9eea821f6c30d))
* check that migration plans are grounded in the inventory ([#38](https://github.com/FarukValjevac/pq-readiness/issues/38)) ([459d03f](https://github.com/FarukValjevac/pq-readiness/commit/459d03ff4fbb66145d26a1051c6973509fcca336)), closes [#19](https://github.com/FarukValjevac/pq-readiness/issues/19)
* classify TLS key-exchange groups and parse host targets ([f82ab00](https://github.com/FarukValjevac/pq-readiness/commit/f82ab00a285f844633cab9f82a2b5c42160cfea3))
* collect every run in a dated folder with PQ_READINESS_OUT ([c6f2732](https://github.com/FarukValjevac/pq-readiness/commit/c6f27325d5df0b6281ba66f49abd04c229e0fda7))
* collect every run in a dated subfolder of PQ_READINESS_OUT ([5ece9ad](https://github.com/FarukValjevac/pq-readiness/commit/5ece9ad0a953bb72519f9cc2e132a506401378a1))
* crypto agility section in the report and CBOM ([#84](https://github.com/FarukValjevac/pq-readiness/issues/84)) ([45e542a](https://github.com/FarukValjevac/pq-readiness/commit/45e542a223d9528023256f532049ceb3324859de))
* deadline data and matching for certificates and code ([#53](https://github.com/FarukValjevac/pq-readiness/issues/53)) ([38d6724](https://github.com/FarukValjevac/pq-readiness/commit/38d67241cf908398302878710d9d6aedf372189c)), closes [#51](https://github.com/FarukValjevac/pq-readiness/issues/51)
* exclude input for the GitHub Action ([#188](https://github.com/FarukValjevac/pq-readiness/issues/188)) ([47f39b0](https://github.com/FarukValjevac/pq-readiness/commit/47f39b07b80c45f371be632d246cd3e4aa25124d))
* fall back to openssl s_client when Python lacks group support ([a65404e](https://github.com/FarukValjevac/pq-readiness/commit/a65404e5b5e741ecdd54447642e8b63432094e14))
* find key and certificate files and read their algorithm ([#74](https://github.com/FarukValjevac/pq-readiness/issues/74)) ([4d0baa3](https://github.com/FarukValjevac/pq-readiness/commit/4d0baa3e5ef74327fd46410abb3dc6a1a796e6fe))
* find RSA and EC key generation in PHP ([#196](https://github.com/FarukValjevac/pq-readiness/issues/196)) ([95e3892](https://github.com/FarukValjevac/pq-readiness/commit/95e3892e837876c94994ae8951f0152328a1c573))
* find RSA and EC key generation in Ruby ([#195](https://github.com/FarukValjevac/pq-readiness/issues/195)) ([cbc68d4](https://github.com/FarukValjevac/pq-readiness/commit/cbc68d44ebc71caf529c01ecafed7f1aeacdee63))
* find Rust key generation in the key rules ([#218](https://github.com/FarukValjevac/pq-readiness/issues/218)) ([0c31f44](https://github.com/FarukValjevac/pq-readiness/commit/0c31f44d4fb167f63533267a3502545c5b63e927))
* fingerprint findings and read and write a baseline file ([fa7a7b4](https://github.com/FarukValjevac/pq-readiness/commit/fa7a7b405db81c1ddab7f1ca24c41264fcbd7acd))
* generate a migration plan from the inventory with an OpenAI-compatible model ([a20f2cf](https://github.com/FarukValjevac/pq-readiness/commit/a20f2cf8f23825b745fdc16e5b07e0fc000558e9))
* GitHub Action that scans a repository and writes SARIF ([#34](https://github.com/FarukValjevac/pq-readiness/issues/34)) ([89e2956](https://github.com/FarukValjevac/pq-readiness/commit/89e2956b8d57be646d2b998c7a0006943f0ed053)), closes [#15](https://github.com/FarukValjevac/pq-readiness/issues/15)
* group repo findings by urgency and show the fix for each ([1d6a8d9](https://github.com/FarukValjevac/pq-readiness/commit/1d6a8d976c96f121129fb3c4f82f6bb3e2069fc1))
* key and certificate inventory in reports, CBOM, SARIF and baseline ([#77](https://github.com/FarukValjevac/pq-readiness/issues/77)) ([d5cd12b](https://github.com/FarukValjevac/pq-readiness/commit/d5cd12bb81d180736e0c41a6334941770dbbfcc9))
* leave paths out of a scan with --exclude ([#187](https://github.com/FarukValjevac/pq-readiness/issues/187)) ([ab21607](https://github.com/FarukValjevac/pq-readiness/commit/ab216077bf76daa380736722caced74db664465b))
* list crypto libraries in the repo command ([68d2b7f](https://github.com/FarukValjevac/pq-readiness/commit/68d2b7f94b82100a1685f70e1986e8981890ca7e))
* list each certificate of the chain in the domain output ([113bdf2](https://github.com/FarukValjevac/pq-readiness/commit/113bdf21daf42be01f2ce1a90b65572d1918cb37))
* load and validate YAML rule files ([dea3f90](https://github.com/FarukValjevac/pq-readiness/commit/dea3f904f048b391123c13e5efc17a3073b19e63))
* mark findings as hard-coded or configurable ([#82](https://github.com/FarukValjevac/pq-readiness/issues/82)) ([7227355](https://github.com/FarukValjevac/pq-readiness/commit/72273554f532168c4377d45d445308de1c10023e))
* Markdown report for codebases with the same layout as domains ([#45](https://github.com/FarukValjevac/pq-readiness/issues/45)) ([1f52a1c](https://github.com/FarukValjevac/pq-readiness/commit/1f52a1c960c198fe22169e4c6a14ddfbb5646f7e)), closes [#42](https://github.com/FarukValjevac/pq-readiness/issues/42)
* match deadlines against certificates and code algorithms ([8cd03a3](https://github.com/FarukValjevac/pq-readiness/commit/8cd03a367b1a06d73be4f345eb6b441725cb39c6))
* merge pull request [#73](https://github.com/FarukValjevac/pq-readiness/issues/73) from FarukValjevac/72-us-12-01-output-folder-env ([c6f2732](https://github.com/FarukValjevac/pq-readiness/commit/c6f27325d5df0b6281ba66f49abd04c229e0fda7))
* migration plan from the inventory with a local or OpenAI-compatible model ([#37](https://github.com/FarukValjevac/pq-readiness/issues/37)) ([406210d](https://github.com/FarukValjevac/pq-readiness/commit/406210d21e09cf2a0e4f52c923f016aa2d55e8d7)), closes [#18](https://github.com/FarukValjevac/pq-readiness/issues/18)
* name the repository in the joint report JSON ([#181](https://github.com/FarukValjevac/pq-readiness/issues/181)) ([c34e756](https://github.com/FarukValjevac/pq-readiness/commit/c34e75638587f8932745baf8b28608d995eb93d1))
* pass a baseline file through the action ([706423b](https://github.com/FarukValjevac/pq-readiness/commit/706423b8cb68121f108080b8a7aa0b27e58bf31f))
* print one line per domain from pq-readiness domain ([bb11af1](https://github.com/FarukValjevac/pq-readiness/commit/bb11af11b9fe41c148f59aa2746bff0470a40d3f))
* probe the TLS handshake with Python 3.15 ssl, post-quantum groups first ([c8baf47](https://github.com/FarukValjevac/pq-readiness/commit/c8baf4763a9d52ff6e1a3ef7e4820921bab9f31b))
* probe TLS version and key-exchange group with post-quantum detection ([#25](https://github.com/FarukValjevac/pq-readiness/issues/25)) ([ade4b0c](https://github.com/FarukValjevac/pq-readiness/commit/ade4b0ce7a09495120c9434dde4fccaf262ae989)), closes [#3](https://github.com/FarukValjevac/pq-readiness/issues/3)
* put generated files into a reports folder that ignores itself ([c13a1f3](https://github.com/FarukValjevac/pq-readiness/commit/c13a1f3fe0420757d143b511942ede187c010092))
* rank findings by post-quantum urgency ([bcccddb](https://github.com/FarukValjevac/pq-readiness/commit/bcccddbf61380fa9ec2ec1811d1af82c6788a5e6))
* rank repo findings by urgency with a fix for each ([#33](https://github.com/FarukValjevac/pq-readiness/issues/33)) ([53d1109](https://github.com/FarukValjevac/pq-readiness/commit/53d1109f6292de701ce947e5cdaa66372eb9f6b4)), closes [#13](https://github.com/FarukValjevac/pq-readiness/issues/13)
* read crypto libraries from npm, Python, Maven and NuGet lockfiles ([4b5e4e7](https://github.com/FarukValjevac/pq-readiness/commit/4b5e4e7d9663f738d6dafe22b9ec0ef3e83e180f))
* read Go, Rust, pnpm, Yarn and Gradle lockfiles ([#78](https://github.com/FarukValjevac/pq-readiness/issues/78)) ([cf6a96f](https://github.com/FarukValjevac/pq-readiness/commit/cf6a96f7c18bf995c770b701fc2c343b65026e49))
* read PHP's composer.lock ([#197](https://github.com/FarukValjevac/pq-readiness/issues/197)) ([03333cc](https://github.com/FarukValjevac/pq-readiness/commit/03333cc4df9085a87f417585ef0fd5907a04f059))
* read Ruby's Gemfile.lock ([#198](https://github.com/FarukValjevac/pq-readiness/issues/198)) ([a9186f2](https://github.com/FarukValjevac/pq-readiness/commit/a9186f2d80116746d795502fc8599ddeb0ff0d33))
* render the repo results as Markdown with the domain report's layout ([414ad03](https://github.com/FarukValjevac/pq-readiness/commit/414ad0385dd58e389af569ba304a70c400729c37))
* report a verdict per domain, in the terminal and as Markdown ([#27](https://github.com/FarukValjevac/pq-readiness/issues/27)) ([eb07791](https://github.com/FarukValjevac/pq-readiness/commit/eb077914d62f89b5989c608b725c2920107e3b0d)), closes [#5](https://github.com/FarukValjevac/pq-readiness/issues/5)
* report crypto libraries and their post-quantum status from lockfiles ([#30](https://github.com/FarukValjevac/pq-readiness/issues/30)) ([a138cc1](https://github.com/FarukValjevac/pq-readiness/commit/a138cc17389b93e07c5fc5b9208e315f9690295d)), closes [#9](https://github.com/FarukValjevac/pq-readiness/issues/9)
* report deadlines per domain and add the ready-but-action-needed verdict ([bfc8cea](https://github.com/FarukValjevac/pq-readiness/commit/bfc8ceab7846491796c5bdca82f73edf7e5de18c))
* rule format and line scanner for codebases ([#28](https://github.com/FarukValjevac/pq-readiness/issues/28)) ([8d438bb](https://github.com/FarukValjevac/pq-readiness/commit/8d438bb30f522f1b2ef7bae2a3b1951229b45338)), closes [#7](https://github.com/FarukValjevac/pq-readiness/issues/7)
* rules for code-signing keys and SSH key settings ([#76](https://github.com/FarukValjevac/pq-readiness/issues/76)) ([c3bb9ca](https://github.com/FarukValjevac/pq-readiness/commit/c3bb9ca66443b2dbbae72e05046c60e5f03e918f))
* rules for long-lived and non-expiring tokens ([#75](https://github.com/FarukValjevac/pq-readiness/issues/75)) ([3e78bed](https://github.com/FarukValjevac/pq-readiness/commit/3e78bed91549937c18a73332825cdd95de5b1e0d))
* scan text files line by line, skipping dependencies and binaries ([518a414](https://github.com/FarukValjevac/pq-readiness/commit/518a414e78fdb54425abbf8c98909aa37d2c5463))
* set the default output folder with PQ_READINESS_OUT ([de0bb2a](https://github.com/FarukValjevac/pq-readiness/commit/de0bb2a4c05fa687160103107672ea0f5b6337f7))
* set up the Python project, CLI skeleton and CI ([#24](https://github.com/FarukValjevac/pq-readiness/issues/24)) ([f6da53c](https://github.com/FarukValjevac/pq-readiness/commit/f6da53cd582eea91ab2a0990c6813cca6fbf4d9c)), closes [#2](https://github.com/FarukValjevac/pq-readiness/issues/2)
* show deadlines under code findings and exit 1 when action is needed ([c297d5e](https://github.com/FarukValjevac/pq-readiness/commit/c297d5ecff47d349b5de49c9a301cfda9f094626))
* show upcoming deadlines and a ready-but-action-needed verdict ([#54](https://github.com/FarukValjevac/pq-readiness/issues/54)) ([495c974](https://github.com/FarukValjevac/pq-readiness/commit/495c974c612e4a3380fe540e25784c0f1d2a7aea)), closes [#51](https://github.com/FarukValjevac/pq-readiness/issues/51)
* show when each deadline was last verified ([#191](https://github.com/FarukValjevac/pq-readiness/issues/191)) ([6e2d227](https://github.com/FarukValjevac/pq-readiness/commit/6e2d227a6628f6bd5e987cc77d66ba6d3dd7d392))
* upgrade advice and runtimes in reports, SARIF and the plan ([#81](https://github.com/FarukValjevac/pq-readiness/issues/81)) ([6b95477](https://github.com/FarukValjevac/pq-readiness/commit/6b9547792751fbd0c5ed7a43ffa11e04a20f16a2))
* use endoflife.date ids for runtime_id ([#215](https://github.com/FarukValjevac/pq-readiness/issues/215)) ([f50af2e](https://github.com/FarukValjevac/pq-readiness/commit/f50af2e36ed05e50298cea34a4a4e2b9682b2775))
* version the deadline file and add last_verified and kind ([#110](https://github.com/FarukValjevac/pq-readiness/issues/110)) ([38e0c4a](https://github.com/FarukValjevac/pq-readiness/commit/38e0c4a83ae25c535ed8a9fe0e666c650bd52803))
* write a CycloneDX 1.6 CBOM ([#31](https://github.com/FarukValjevac/pq-readiness/issues/31)) ([a44456f](https://github.com/FarukValjevac/pq-readiness/commit/a44456f773b8f649f601f0b665e2faf44332378d)), closes [#11](https://github.com/FarukValjevac/pq-readiness/issues/11)
* write all generated files into a self-ignoring reports folder ([#46](https://github.com/FarukValjevac/pq-readiness/issues/46)) ([e896fc8](https://github.com/FarukValjevac/pq-readiness/commit/e896fc87e856b2e65ec226c3797a36901a709173)), closes [#43](https://github.com/FarukValjevac/pq-readiness/issues/43)
* write domain results as JSON for the joint report ([#119](https://github.com/FarukValjevac/pq-readiness/issues/119)) ([746056f](https://github.com/FarukValjevac/pq-readiness/commit/746056f0372f8eec345ef06c43efa96f73ce075d))
* write every report into the reports folder, flags without a value use default names ([b09eb0b](https://github.com/FarukValjevac/pq-readiness/commit/b09eb0b5d39d0df465de5e5a039a307b03ef4451))
* write repo results as JSON for the joint report ([#118](https://github.com/FarukValjevac/pq-readiness/issues/118)) ([584d96a](https://github.com/FarukValjevac/pq-readiness/commit/584d96a9e90fe530a8264fd29b6d56c9525fb423))
* write SARIF 2.1.0 for GitHub code scanning ([#32](https://github.com/FarukValjevac/pq-readiness/issues/32)) ([89895b3](https://github.com/FarukValjevac/pq-readiness/commit/89895b3b7f46e0d6b03c8371967e03095d8ef108)), closes [#12](https://github.com/FarukValjevac/pq-readiness/issues/12)
* write the domain report as Markdown with --markdown ([15624bd](https://github.com/FarukValjevac/pq-readiness/commit/15624bd6b172cd7757b80a441c88447d72b326e1))


### Bug Fixes

* create the folder of an explicit output path ([#237](https://github.com/FarukValjevac/pq-readiness/issues/237)) ([2c03800](https://github.com/FarukValjevac/pq-readiness/commit/2c038000d25c5e9f93e51965c7ecc73c0a462a96))
* do not report certificate validity as token lifetime ([#194](https://github.com/FarukValjevac/pq-readiness/issues/194)) ([1d2af21](https://github.com/FarukValjevac/pq-readiness/commit/1d2af21c27384800e85d91f1d9834e950bd05b62))
* quote library notes so commas don't cut them off ([49d6a15](https://github.com/FarukValjevac/pq-readiness/commit/49d6a15375b0d060cccb51a994ee64130a73c2e3))
* report only OpenSSH private keys as SSH keys ([#193](https://github.com/FarukValjevac/pq-readiness/issues/193)) ([40cb34e](https://github.com/FarukValjevac/pq-readiness/commit/40cb34e3a593cf30a759879586ba9fb2a0b607ff))
* update the NIST deadlines to the final IR 8547 ([#109](https://github.com/FarukValjevac/pq-readiness/issues/109)) ([d4ab32e](https://github.com/FarukValjevac/pq-readiness/commit/d4ab32ea26b24a98b1523c84c2d55cf1ae516f22))


### Documentation

* add AGENTS.md for coding agents ([#100](https://github.com/FarukValjevac/pq-readiness/issues/100)) ([841ec7e](https://github.com/FarukValjevac/pq-readiness/commit/841ec7e836af1888cf4cc09f06f83dc322c113f3))
* add CONTRIBUTING.md, SECURITY.md and the CI badge ([#96](https://github.com/FarukValjevac/pq-readiness/issues/96)) ([d1c816b](https://github.com/FarukValjevac/pq-readiness/commit/d1c816b7fd31d9c51b5122649c8ecd6cffe86754))
* add deadlines to the changelog ([cc57dd2](https://github.com/FarukValjevac/pq-readiness/commit/cc57dd25e4fdd192154f4e366dec99ee8c647c05))
* add decisions, interfaces and the plan to the repository ([#138](https://github.com/FarukValjevac/pq-readiness/issues/138)) ([187a7e1](https://github.com/FarukValjevac/pq-readiness/commit/187a7e106080c152572ed65b7857bc71c8c0070a))
* add the changelog for 0.1.0 ([85e2f19](https://github.com/FarukValjevac/pq-readiness/commit/85e2f196deed05ecf2fbe4ba6679d18274ad7c37))
* add the deadline axis and the new measurement to the approach ([81293d6](https://github.com/FarukValjevac/pq-readiness/commit/81293d63056ba8eda089843aa43c2b70006acc3e))
* add the minimum complete product (v1.0) to the plan ([#170](https://github.com/FarukValjevac/pq-readiness/issues/170)) ([a4a916c](https://github.com/FarukValjevac/pq-readiness/commit/a4a916c709bd4f329d64103133d3337c06e94707))
* add the pull request template shared with stackexpiry ([#124](https://github.com/FarukValjevac/pq-readiness/issues/124)) ([d12ae3c](https://github.com/FarukValjevac/pq-readiness/commit/d12ae3c09167db9f2b342970f89b5fd0231f8cb3))
* add the repository field to the joint report format ([#180](https://github.com/FarukValjevac/pq-readiness/issues/180)) ([e4db7cb](https://github.com/FarukValjevac/pq-readiness/commit/e4db7cbc0a32c99c212fbc86b76aa409a409a3ec))
* allow only squash merge ([#220](https://github.com/FarukValjevac/pq-readiness/issues/220)) ([db9892a](https://github.com/FarukValjevac/pq-readiness/commit/db9892a7d92ab3881a5d9a0a037e6115d0a64aa4))
* describe stackexpiry's items and new enum values ([#204](https://github.com/FarukValjevac/pq-readiness/issues/204)) ([1822cc1](https://github.com/FarukValjevac/pq-readiness/commit/1822cc17fd1c4c2f8f8106b85dea998d40409e9c))
* describe the domain command ([664ce7e](https://github.com/FarukValjevac/pq-readiness/commit/664ce7e22f5ec463d529abe57d174b7887326cd3))
* describe the method, classification, validation and limits ([e13eb56](https://github.com/FarukValjevac/pq-readiness/commit/e13eb5684e3ef2c44a6e08427dc8c3efd1ec258d))
* describe the plan coverage check ([18518dd](https://github.com/FarukValjevac/pq-readiness/commit/18518dd5fc67a232717b8b185f762256f4e47c6a))
* describe the repo command ([eed859f](https://github.com/FarukValjevac/pq-readiness/commit/eed859f52c05ee70317b723ade215d071ceb94cb))
* explain how to add a deadline ([#112](https://github.com/FarukValjevac/pq-readiness/issues/112)) ([a5a8927](https://github.com/FarukValjevac/pq-readiness/commit/a5a89273547c99fb4031cf2a0549006919e7aeb7))
* explain how to take an issue in CONTRIBUTING ([#131](https://github.com/FarukValjevac/pq-readiness/issues/131)) ([172bd99](https://github.com/FarukValjevac/pq-readiness/commit/172bd99ae4afdaf7c41d8cb9b1078eedca35b8f3))
* explain the baseline workflow ([35ab7bf](https://github.com/FarukValjevac/pq-readiness/commit/35ab7bf4b6534c72c5aa0c5c0291eaf490f7a94a))
* explain the migration plan and its settings ([1b4a776](https://github.com/FarukValjevac/pq-readiness/commit/1b4a7761c6f70859291a6537107226d607c936d2))
* explain the urgency order of repo findings ([865b638](https://github.com/FarukValjevac/pq-readiness/commit/865b638ded84e47ac1f4b74e0b09413253b31509))
* explain today's exposure vs upcoming deadlines in the README ([2408154](https://github.com/FarukValjevac/pq-readiness/commit/2408154673b27817c54786edc44169cd51928482))
* explain usage step by step, from install to the reports folder ([b4dd7c7](https://github.com/FarukValjevac/pq-readiness/commit/b4dd7c79f5659a5800de884ac9afbd7262abbcdd))
* explain verdicts, the Markdown report and exit codes ([33e14c8](https://github.com/FarukValjevac/pq-readiness/commit/33e14c8f19dec59a40094ad2fcda4d70f681163d))
* finish a taken issue within 12 hours ([#186](https://github.com/FarukValjevac/pq-readiness/issues/186)) ([16ce4f3](https://github.com/FarukValjevac/pq-readiness/commit/16ce4f3a38cdec7ab99cbfefecbc528e990c90ed))
* horizon option and two time horizons in the docs ([#55](https://github.com/FarukValjevac/pq-readiness/issues/55)) ([7100b10](https://github.com/FarukValjevac/pq-readiness/commit/7100b10b86ea6c6283f2b3142825e6fb239cdf72)), closes [#52](https://github.com/FarukValjevac/pq-readiness/issues/52)
* install from PyPI and release by tag ([#144](https://github.com/FarukValjevac/pq-readiness/issues/144)) ([d3407a3](https://github.com/FarukValjevac/pq-readiness/commit/d3407a3ccef21787e7161648e66fb97f4feb0bfb))
* install table and command overview in the README ([#149](https://github.com/FarukValjevac/pq-readiness/issues/149)) ([274ae47](https://github.com/FarukValjevac/pq-readiness/commit/274ae47adb5b3046369746433f33c99f85d53a7b))
* install with Homebrew ([#173](https://github.com/FarukValjevac/pq-readiness/issues/173)) ([a58e906](https://github.com/FarukValjevac/pq-readiness/commit/a58e906c1cfc947c4990372538ef502d410d67f3))
* keep publishing to the Marketplace a manual step ([#249](https://github.com/FarukValjevac/pq-readiness/issues/249)) ([28e7a57](https://github.com/FarukValjevac/pq-readiness/commit/28e7a570fdbf3cc6b0a625affb9e959fa49828d0))
* keep the examples identical to real output ([1d568b0](https://github.com/FarukValjevac/pq-readiness/commit/1d568b0468d9520442533f536c657f0f0675c4a5))
* label contributor issues contributions welcome ([#222](https://github.com/FarukValjevac/pq-readiness/issues/222)) ([c5223c4](https://github.com/FarukValjevac/pq-readiness/commit/c5223c4ca3b945ee04418494a385768a9a2f1f99))
* link the GitHub Marketplace listing ([#211](https://github.com/FarukValjevac/pq-readiness/issues/211)) ([8dc2473](https://github.com/FarukValjevac/pq-readiness/commit/8dc2473ce3a0bbbaefa29da1a705b56eef02481e))
* link the joint example workflow ([#184](https://github.com/FarukValjevac/pq-readiness/issues/184)) ([268bc16](https://github.com/FarukValjevac/pq-readiness/commit/268bc16347270cbcf49fb2ee7fd2ce765844a5a2))
* make a comment enough to take an issue ([#133](https://github.com/FarukValjevac/pq-readiness/issues/133)) ([c0bc9c1](https://github.com/FarukValjevac/pq-readiness/commit/c0bc9c1aa5fe93b85d4f9e7416d92945152f9338))
* mention the CBOM output ([3d8abe7](https://github.com/FarukValjevac/pq-readiness/commit/3d8abe7aea31b7658ce51d0307da4f9f6c5f2441))
* mention the certificate chain in the domain command ([2684bb1](https://github.com/FarukValjevac/pq-readiness/commit/2684bb1ad986819a2b796bb7ae96e977675a746d))
* mention the SARIF output ([1baeafc](https://github.com/FarukValjevac/pq-readiness/commit/1baeafc68802b225e9562efc57fc6356ffefe5ba))
* merge release pull requests without review or workflow approval ([#255](https://github.com/FarukValjevac/pq-readiness/issues/255)) ([437c635](https://github.com/FarukValjevac/pq-readiness/commit/437c6359893a670b6de0fad5986f1cb9f1e9a632))
* never expose a secret ([#176](https://github.com/FarukValjevac/pq-readiness/issues/176)) ([51ceb2f](https://github.com/FarukValjevac/pq-readiness/commit/51ceb2f3b24ff212dcd3937f0d4d81dc44d5e679))
* number the advanced usage steps ([c941864](https://github.com/FarukValjevac/pq-readiness/commit/c9418648bd76e3b6bbbe5722b5f74a994154e68d))
* point CLAUDE.md to AGENTS.md ([#102](https://github.com/FarukValjevac/pq-readiness/issues/102)) ([0c4c1e3](https://github.com/FarukValjevac/pq-readiness/commit/0c4c1e30b43834ec537360f30c6aa34e6f66a35a))
* point the install and action examples to v0.2.0 ([289b5b1](https://github.com/FarukValjevac/pq-readiness/commit/289b5b1e0516b0d2405e1b34a70c8ebd932d54df))
* point the install examples to v0.3.0 ([9211312](https://github.com/FarukValjevac/pq-readiness/commit/9211312fabdb4c3ffa645aacf4cb558bf1a99b6e))
* point the install examples to v1.1.0 ([#85](https://github.com/FarukValjevac/pq-readiness/issues/85)) ([a61c6c9](https://github.com/FarukValjevac/pq-readiness/commit/a61c6c9c1f4393102768a1a9e55b5378c4d926b3))
* point the README to stackexpiry ([#91](https://github.com/FarukValjevac/pq-readiness/issues/91)) ([5de7fd5](https://github.com/FarukValjevac/pq-readiness/commit/5de7fd56528ad58bfb3b04b7a5a36c540ae39c1d))
* README with how to use and a write-up of the approach ([#39](https://github.com/FarukValjevac/pq-readiness/issues/39)) ([c6c39c1](https://github.com/FarukValjevac/pq-readiness/commit/c6c39c1b06baed2b935fa83161980b326b615aa6)), closes [#21](https://github.com/FarukValjevac/pq-readiness/issues/21)
* record that only the maintainer pushes release tags ([#147](https://github.com/FarukValjevac/pq-readiness/issues/147)) ([74ff1c6](https://github.com/FarukValjevac/pq-readiness/commit/74ff1c61d2730c2759fe11dd20183e6486089711))
* record the test on three public repositories ([#179](https://github.com/FarukValjevac/pq-readiness/issues/179)) ([336bdd8](https://github.com/FarukValjevac/pq-readiness/commit/336bdd8809b29f2449a207785b841a8678a4a36a))
* rewrite the README with a clear how-to-use section ([fecca3a](https://github.com/FarukValjevac/pq-readiness/commit/fecca3aa414fc5b5e5c3a26d102ca65019e7cb93))
* show how to use the GitHub Action ([fc32926](https://github.com/FarukValjevac/pq-readiness/commit/fc32926f38d6b6aec6562a915121cd1ebc2d2d47))
* simplify taking an issue to a comment ([#135](https://github.com/FarukValjevac/pq-readiness/issues/135)) ([856696f](https://github.com/FarukValjevac/pq-readiness/commit/856696fb07f25e44ceca0e209d2512c08172be73))
* step-by-step usage in the README ([#47](https://github.com/FarukValjevac/pq-readiness/issues/47)) ([db3a4e6](https://github.com/FarukValjevac/pq-readiness/commit/db3a4e65661c37fb076cf7ce0fe1427deacb3fbf)), closes [#44](https://github.com/FarukValjevac/pq-readiness/issues/44)
* tag only the merged version commit ([#202](https://github.com/FarukValjevac/pq-readiness/issues/202)) ([175f292](https://github.com/FarukValjevac/pq-readiness/commit/175f29229bb20eb94e6a6e5cee39d81af911b12e))
* update the reproducibility commands and the changelog ([109f4fa](https://github.com/FarukValjevac/pq-readiness/commit/109f4fa72e3f4617fad3bbd8cf4590a4c9723772))

## [1.9.1](https://github.com/FarukValjevac/pq-readiness/compare/v1.9.0...v1.9.1) (2026-12-10)


### Documentation

* keep publishing to the Marketplace a manual step ([#249](https://github.com/FarukValjevac/pq-readiness/issues/249)) ([28e7a57](https://github.com/FarukValjevac/pq-readiness/commit/28e7a570fdbf3cc6b0a625affb9e959fa49828d0))

## 1.9.0 (2026-12-10)

- Rust: RSA and EC key generation in `*.rs` files (`rsa`, `openssl` and `ring` crates) is now found by the key
  rules.
- Terminal output: section headings in bold when the output is a terminal. `--no-color` (or `NO_COLOR`) keeps it
  plain; output to a pipe or a file stays plain text as before. The JSON report, exit codes and stderr lines are
  unchanged.
- An explicit output path in a folder that does not exist yet now creates the folder instead of failing.

## 1.8.0 (2026-12-09)

- Joint report JSON: two new optional item fields for matching on stable ids. `purl` is the package URL of a
  library (as in the CBOM), and `runtime_id` the runtime's endoflife.date id (`go`, `nodejs`, `dotnet`, `openssl`,
  or `java`). Both are `null` on other items; `schema_version` stays 1.
- CBOM: a library without a version in its lockfile gets a purl without `@?`.
- README: link to the Action's GitHub Marketplace listing.

## 1.7.0 (2026-12-08)

- Ruby and PHP: RSA and EC key generation in `*.rb` (`OpenSSL::PKey`) and `*.php` (`openssl_pkey_new`, phpseclib)
  files, and the lockfiles `Gemfile.lock` and `composer.lock`, with `jwt` and `firebase/php-jwt` in the catalogue.
- Fewer false positives: PEM private keys used for TLS are no longer also reported as SSH keys, and certificate or
  CRL validity is no longer reported as a long-lived token. Both were found by testing on public repositories.

## 1.6.0 (2026-12-08)

Completes the minimum complete product (v1.0) planned with stackexpiry.

- `repo --exclude GLOB` (repeatable) leaves paths out of a scan, for code rules, keys, libraries and runtimes alike;
  the Action has an `exclude` input (one glob per line). Same option and input in stackexpiry.
- Reports show when each deadline was last verified: "verified on YYYY-MM-DD" (contributed by Shubham Mohite).
- Releases no longer hold the Homebrew update for GitHub's macOS runner; macOS is still checked.
- Docs: the joint example workflow is linked from the README, and contributors finish a taken issue within 12 hours.

## 1.5.0 (2026-12-08)

- With Homebrew: `brew install FarukValjevac/tap/pq-readiness` (macOS, Linux). Each release updates the formula.
- `--json` items carry `repository`, the git remote `origin` as `host/owner/repo`, so stackexpiry's joint report
  lists a repository once (`docs/INTERFACES.md`, C4). `null` for domains and without `origin`.
- A monthly check opens an issue for each deadline not verified for 90 days or whose source fails or redirects.
- Docs: the minimum complete product (v1.0) in the implementation plan, the test on three public repositories in
  `docs/approach.md`, and the rule never to expose a secret.

## 1.4.0 (2026-12-07)

- On PyPI: run it with `uvx pq-readiness` or install it with `uv tool install pq-readiness` or
  `pipx install pq-readiness`. Each release tag publishes to PyPI through trusted publishing.
- `--json FILE` for `domain` and `repo`: one item per key exchange, certificate chain, finding, library, runtime and
  key file, with the verdict, the fix and the ids of the deadlines that apply. The format is shared with
  [stackexpiry](https://github.com/FarukValjevac/stackexpiry), whose `report` puts these results on its timeline
  (see `docs/INTERFACES.md`).
- `--hosts-file FILE` checks many domains in one run (one per line, `#` comments allowed), several at a time, with
  one combined report. Duplicates are checked once.
- `pq-readiness --version` reports the installed version (it was fixed at 1.1.0 in the v1.2.0 and v1.3.0 tags).
- `docs/DECISIONS.md`, `docs/INTERFACES.md` and the implementation plan are in the repository; CONTRIBUTING explains
  how to take an issue.

## 1.3.0 (2026-12-07)

- The NIST deadlines follow the final NIST IR 8547 (October 2026): quantum-vulnerable public-key algorithms of every
  key size are deprecated from 2031-01-01 (the draft only covered 112-bit keys) and disallowed from 2036-01-01
  (previously 2035-01-01). Both are now `final`.
- `deadlines.yaml` has a versioned format shared with [stackexpiry](https://github.com/FarukValjevac/stackexpiry),
  which imports it: `schema_version: 1`, and every entry has `kind` (distrust, deprecation, disallowed) and
  `last_verified`. A JSON schema (`deadlines.schema.json`) ships next to it and is checked in CI.
- CONTRIBUTING.md explains how to add or fix a deadline.
- The GitHub Action uses `astral-sh/setup-uv@v7` and `github/codeql-action/upload-sarif@v4`.
- The v1.3.0 release tag was published with the version still set to 1.1.0, so `pq-readiness --version` prints
  1.1.0 for that tag; versions installed from `main` after it print 1.3.0.

## 1.2.0 (2026-12-07)

- README points to stackexpiry: pq-readiness checks what is affected, stackexpiry shows by when.
- CONTRIBUTING.md, SECURITY.md (private vulnerability reporting), issue forms for bugs and deadlines, AGENTS.md for
  coding agents.
- Dependabot, CodeQL and dependency review on every pull request.
- No change to the tool itself; its version still reported 1.1.0.

## 1.1.0 (2026-12-06)

- Keys and certificates stored in a codebase (PEM, DER, OpenSSH, JWK) are inventoried with kind, algorithm, size and
  expiry; a private key fails the check. Only metadata is reported, never key material.
- Rules for long-lived and non-expiring tokens, code and commit signing (Git, cosign, jarsigner, signtool, apksigner)
  and SSH settings (`KexAlgorithms` without a post-quantum hybrid, host keys, `ssh-keygen`).
- Lockfiles of Go, Rust, pnpm, Yarn and Gradle.
- The library catalogue covers Go and Rust and more Python, Java and .NET libraries, each with a source and a review
  date; jose (6.1.0) and pycryptodome (4.2.0) are now post-quantum capable.
- Runtime versions (Go, Node.js, Java, .NET, OpenSSL) are checked for ML-KEM / ML-DSA support.
- Every library and runtime that needs action names the version to upgrade to or the replacement, with its source.
- Crypto agility: each finding is marked hard-coded or configurable, TLS and SSH key-exchange lists are checked for a
  hybrid offered first with a classical fallback, and reports and the CBOM show agility indicators.
- `PQ_READINESS_OUT` collects every run in a dated folder.

## 0.3.0 (2026-12-05)

- Upcoming deadlines: published dates (Chrome's P-256 CA distrust on 2027-03-15, NIST IR 8547 draft 2031/2035) in a
  data file, matched against certificates and code findings, with days left and the fix.
- New verdict "ready, action needed by DATE" for domains that are ready today but hit a deadline within `--horizon`
  days (default 365); exit code 1.

## 0.2.0 (2026-12-05)

- Both commands write a Markdown report with the same layout on every run.
- Generated files go into `reports/` (or `--out DIR`), which ignores itself in Git; `--cbom`, `--sarif` and `--plan`
  work without a file name.
- README: usage step by step.

## 0.1.0 (2026-12-05)

First release.

- `pq-readiness domain`: TLS version and negotiated key-exchange group (hybrid post-quantum detection), certificate
  chain analysis, verdict per domain (ready, partly ready, not ready), Markdown report.
- `pq-readiness repo`: rule-based scan for RSA, ECDSA, ECDH, classical JWT algorithms, TLS settings and SSH keys;
  crypto libraries from npm, Python, Maven and NuGet lockfiles; findings ranked by urgency with fixes.
- Outputs: CycloneDX 1.6 CBOM, SARIF 2.1.0, migration plan by a local or OpenAI-compatible model with grounding check.
- Baseline file so checks fail only on new findings; composite GitHub Action.
