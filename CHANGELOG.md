## [v1.43.0](https://github.com/docling-project/docling-serve/releases/tag/v1.43.0) - 2026-12-14

### Feature

* Add asynchronous extraction endpoint ([#695](https://github.com/docling-project/docling-serve/issues/695)) ([`6d5c178`](https://github.com/docling-project/docling-serve/commit/6d5c1785e447b59bfc1c4e60c421d0d2a5a8b094))
* ASR presets for audio and video inputs ([#762](https://github.com/docling-project/docling-serve/issues/762)) ([`6922fe7`](https://github.com/docling-project/docling-serve/commit/6922fe72eb2e7ef898b8350c6d46a69c6180b1dc))
* Support AWS identity for managed S3 artifact storage ([#825](https://github.com/docling-project/docling-serve/issues/825)) ([`c0188ee`](https://github.com/docling-project/docling-serve/commit/c0188ee554de1d6f4b934f100b9cdcbf1208f615))

### Fix

* Update locked dependencies ([#836](https://github.com/docling-project/docling-serve/issues/836)) ([`8d7980e`](https://github.com/docling-project/docling-serve/commit/8d7980e0a77f3443f0a6921fc47d7e117cc0e3eb))
* Require explicit credentials in request sources and targets ([#831](https://github.com/docling-project/docling-serve/issues/831)) ([`1f35acb`](https://github.com/docling-project/docling-serve/commit/1f35acb428fb85d0c7533ce7198d8214abfa783b))
* **image:** Install DejaVu Sans so non-embedded standard-14 PDF fonts render ([#835](https://github.com/docling-project/docling-serve/issues/835)) ([`41b960c`](https://github.com/docling-project/docling-serve/commit/41b960c05de94e8a600acb7d976f3aeb9e4d5d9b))

### Docling libraries included in this release:
- docling-core 2.110.0
- docling-ibm-models 4.0.5
- docling-jobkit 3.11.0
- docling-mcp 3.5.1
- docling-parse 7.29.1
- docling-serve 1.43.0
- docling-slim 2.159.0

## [v1.42.0](https://github.com/docling-project/docling-serve/releases/tag/v1.42.0) - 2026-12-10

### Feature

* Updated dependencies - docling 1.58.0 ([#830](https://github.com/docling-project/docling-serve/issues/830)) ([`cd0cef4`](https://github.com/docling-project/docling-serve/commit/cd0cef46973fcdc632ad92e73c5cd9cf6c790112))
* Publish only the stable CUDA 13.2 image, with floating cu13 alias ([#813](https://github.com/docling-project/docling-serve/issues/813)) ([`ce186d7`](https://github.com/docling-project/docling-serve/commit/ce186d76ada9ac09e8ea3044ce51e30a70a17d67))

### Fix

* **ui:** Bump ws to 8.23.1 ([#821](https://github.com/docling-project/docling-serve/issues/821)) ([`69fd197`](https://github.com/docling-project/docling-serve/commit/69fd19786fb947412da5dbed7b1616d64cbe0636))
* **policy:** Reject a default OCR preset the allowlist excludes ([#794](https://github.com/docling-project/docling-serve/issues/794)) ([`1794712`](https://github.com/docling-project/docling-serve/commit/17947128b68fee19b506ecfc52fc2129e125584c))
* **policy:** Reject disallowed custom stage configs before enqueueing ([#800](https://github.com/docling-project/docling-serve/issues/800)) ([`d7843cd`](https://github.com/docling-project/docling-serve/commit/d7843cd3f1672f77afa6b5afd43122a627ff1c4d))
* **callbacks:** Report the field a callback object got wrong ([#795](https://github.com/docling-project/docling-serve/issues/795)) ([`beee413`](https://github.com/docling-project/docling-serve/commit/beee41308308a3588e3d70ff8118ea2fd6f0c5b4))
* **ui:** Show reset and loaded values in the JSON option boxes ([#807](https://github.com/docling-project/docling-serve/issues/807)) ([`06d386f`](https://github.com/docling-project/docling-serve/commit/06d386f9fb57ea473ee244d30ac9a8840b85839a))
* **ui:** Let the file picker take the same file again ([#806](https://github.com/docling-project/docling-serve/issues/806)) ([`1fddab3`](https://github.com/docling-project/docling-serve/commit/1fddab3ac78a40d2cf07372bcec72e6183a8e037))
* **ui:** Keep commas typed in comma-separated list options ([#805](https://github.com/docling-project/docling-serve/issues/805)) ([`4ddcea9`](https://github.com/docling-project/docling-serve/commit/4ddcea905c599c6ee265b678781f71f66237f0c4))
* **ui:** Let the shell expand the API key in the copied curl command ([#804](https://github.com/docling-project/docling-serve/issues/804)) ([`c6e7521`](https://github.com/docling-project/docling-serve/commit/c6e75214815417011cd55d4e444308437cca4dfa))
* **cli:** Start on Windows consoles that can't encode the rocket emoji ([#799](https://github.com/docling-project/docling-serve/issues/799)) ([`d102ec7`](https://github.com/docling-project/docling-serve/commit/d102ec70ad1f384c07b9cd131e7b6f4e6edfdfde))

### Documentation

* Point discussions links at the docling repo ([#819](https://github.com/docling-project/docling-serve/issues/819)) ([`19d7638`](https://github.com/docling-project/docling-serve/commit/19d763835c24395ccb5ac600ff58a213dea48b11))
* Add AGENTS.md with guidance for AI coding agents ([#812](https://github.com/docling-project/docling-serve/issues/812)) ([`7e489f4`](https://github.com/docling-project/docling-serve/commit/7e489f466b2a0904e7a6a405d5a4f3bb2e12aa1d))
* Make async conversion examples runnable ([#798](https://github.com/docling-project/docling-serve/issues/798)) ([`b8d4efc`](https://github.com/docling-project/docling-serve/commit/b8d4efcea653f7a31a6e538a2863f8c463467a5b))

### Docling libraries included in this release:
- docling-core 2.110.0
- docling-ibm-models 4.0.5
- docling-jobkit 3.10.1
- docling-mcp 3.5.1
- docling-parse 7.29.0
- docling-serve 1.42.0
- docling-slim 2.158.0

## [v1.41.0](https://github.com/docling-project/docling-serve/releases/tag/v1.41.0) - 2026-12-01

### Feature

* Update deps for Granite-Docling v2 and make it the default VLM preset ([#802](https://github.com/docling-project/docling-serve/issues/802)) ([`4ad9420`](https://github.com/docling-project/docling-serve/commit/4ad9420a5c17266889dac25b78ac54c2b8eacede))
* **rocm:** Add ROCm 10.1 gfx1151 packaging and container targets ([#769](https://github.com/docling-project/docling-serve/issues/769)) ([`72f3312`](https://github.com/docling-project/docling-serve/commit/72f3312f13eed907ec57f980c434b0eebd8d1b35))

### Fix

* **cli:** Report missing optional versions in --version ([#797](https://github.com/docling-project/docling-serve/issues/797)) ([`0917fbe`](https://github.com/docling-project/docling-serve/commit/0917fbe2f0049d41c9f21c51a97d827e70f64ad7))
* Require the API key on the /v1/memory management endpoints ([#792](https://github.com/docling-project/docling-serve/issues/792)) ([`538a40a`](https://github.com/docling-project/docling-serve/commit/538a40a6e79a8b1abcd551f35bef865d4b8a07d7))
* Don't fail /v1/memory/stats on hosts without cgroup v2 ([#791](https://github.com/docling-project/docling-serve/issues/791)) ([`3565550`](https://github.com/docling-project/docling-serve/commit/35655509b6df8312df9c12c51fc7f91ae72de169))
* **settings:** Warn about the renamed Ray settings given in the environment ([#783](https://github.com/docling-project/docling-serve/issues/783)) ([`ec5dc1f`](https://github.com/docling-project/docling-serve/commit/ec5dc1f8892079f1c380abe3f2e9b010a4460ef8))
* **otel:** Keep the parent tracestate in the sampling result ([#784](https://github.com/docling-project/docling-serve/issues/784)) ([`e1c626c`](https://github.com/docling-project/docling-serve/commit/e1c626cb39afabe30952847733ff7e8ff5d7fbdb))
* Correct fallback filename suffix and version response typo ([#789](https://github.com/docling-project/docling-serve/issues/789)) ([`7193956`](https://github.com/docling-project/docling-serve/commit/719395666f6a92f9b65530c7a7456286a03df991))
* **lifespan:** Invert scratch directory cleanup condition ([#790](https://github.com/docling-project/docling-serve/issues/790)) ([`77b787f`](https://github.com/docling-project/docling-serve/commit/77b787fca49f626db3b95596cba447c43de9e691))

### Documentation

* Document preset, RQ and Ray engine settings missing from configuration.md ([#796](https://github.com/docling-project/docling-serve/issues/796)) ([`cc61caf`](https://github.com/docling-project/docling-serve/commit/cc61caf31a04f5a9cff2788e83210dbe1a1fec92))
* Document request limits and custom config settings missing from configuration.md ([#793](https://github.com/docling-project/docling-serve/issues/793)) ([`5ee207c`](https://github.com/docling-project/docling-serve/commit/5ee207cade7e1cfdcf03f5231690af6092ed1e80))

### Docling libraries included in this release:
- docling-core 2.108.0
- docling-ibm-models 4.0.5
- docling-jobkit 3.10.0
- docling-mcp 3.5.1
- docling-parse 7.28.0
- docling-serve 1.41.0
- docling-slim 2.155.0

## [v1.40.0](https://github.com/docling-project/docling-serve/releases/tag/v1.40.0) - 2026-11-26

### Feature

* Unload idle local models and release allocator caches ([#741](https://github.com/docling-project/docling-serve/issues/741)) ([`2cf64e1`](https://github.com/docling-project/docling-serve/commit/2cf64e1e6807efef42e07cbedbbcd80b2ad1468e))
* Add settings to disable callbacks and limit them per request ([#780](https://github.com/docling-project/docling-serve/issues/780)) ([`46a67e8`](https://github.com/docling-project/docling-serve/commit/46a67e8e295ae3af65b80737b80465e26cd502ea))

### Fix

* Update dependencies ([#782](https://github.com/docling-project/docling-serve/issues/782)) ([`6261380`](https://github.com/docling-project/docling-serve/commit/62613802466365a50720be9f1b4b2da4c49fafa2))
* Warn when the local engine runs with several workers ([#781](https://github.com/docling-project/docling-serve/issues/781)) ([`98113b5`](https://github.com/docling-project/docling-serve/commit/98113b588915a88609f5c2b14b5f1c04fabf5fd1))
* **ui:** Bump vite and source-map-js to fix security advisories ([#779](https://github.com/docling-project/docling-serve/issues/779)) ([`3a21c95`](https://github.com/docling-project/docling-serve/commit/3a21c95f031bbbfbcbd8c2183fc36807d20f152e))
* Make header-to-log propagation stricter ([#778](https://github.com/docling-project/docling-serve/issues/778)) ([`4acdd40`](https://github.com/docling-project/docling-serve/commit/4acdd408acfdf8a142ce2b9a4a423c2fe263da86))

### Docling libraries included in this release:
- docling-core 2.108.0
- docling-ibm-models 4.0.4
- docling-jobkit 3.10.0
- docling-mcp 3.5.1
- docling-parse 7.28.0
- docling-serve 1.40.0
- docling-slim 2.153.0

## [v1.39.0](https://github.com/docling-project/docling-serve/releases/tag/v1.39.0) - 2026-11-23

### Feature

* Add DOCLING_SERVE_ALLOWED_PIPELINES and DOCLING_SERVE_DEFAULT_PIPELINE ([#715](https://github.com/docling-project/docling-serve/issues/715)) ([`a97b3ec`](https://github.com/docling-project/docling-serve/commit/a97b3ec3d313b6159a3748eec73d977e8ab806fe))
* Name zip downloads after the source document ([#732](https://github.com/docling-project/docling-serve/issues/732)) ([`335456f`](https://github.com/docling-project/docling-serve/commit/335456fbe6da9e127c94633db962f78056b13aea))
* **metrics:** Add aggregate RQ worker counts by queue and state ([#738](https://github.com/docling-project/docling-serve/issues/738)) ([`31fd6ec`](https://github.com/docling-project/docling-serve/commit/31fd6ecad6fa9de72f60f6695b9ef4dc0dfd1383))
* **metrics:** Fail-closed RQ collector with health gauges and configured-queue reporting ([#739](https://github.com/docling-project/docling-serve/issues/739)) ([`69fb058`](https://github.com/docling-project/docling-serve/commit/69fb0588c5e04e09b4b6b6a8edf9613e812b3c36))

### Fix

* Updated depencencies ([#776](https://github.com/docling-project/docling-serve/issues/776)) ([`568b065`](https://github.com/docling-project/docling-serve/commit/568b0652e1c27a21adee33a3c88947e30d95f4ec))
* Require docling-jobkit 3.10.0 ([#775](https://github.com/docling-project/docling-serve/issues/775)) ([`e5fc8e5`](https://github.com/docling-project/docling-serve/commit/e5fc8e5d222d7582221fd4344fb3d5f67d5be737))
* Preserve required nested and dictionary form fields ([#758](https://github.com/docling-project/docling-serve/issues/758)) ([`7fe44f2`](https://github.com/docling-project/docling-serve/commit/7fe44f242f7ceaddefb7acd9e3dffb40fcfc0201))
* Check the expandable source pairing when a batch request has no target ([#756](https://github.com/docling-project/docling-serve/issues/756)) ([`9eb92bb`](https://github.com/docling-project/docling-serve/commit/9eb92bb878d501c576c0a5696925aa783963fff7))
* Keep starting when an undeclared version lookup finds nothing ([#753](https://github.com/docling-project/docling-serve/issues/753)) ([`e3d44cf`](https://github.com/docling-project/docling-serve/commit/e3d44cf96b46d9f1a84e5580f7e2f44d9144c43c))
* Report a failed task's failure on the sync endpoints ([#767](https://github.com/docling-project/docling-serve/issues/767)) ([`4fb7935`](https://github.com/docling-project/docling-serve/commit/4fb7935853d973a8a8f494132a96eb1c65915432))
* Updated pinned dependencies ([#773](https://github.com/docling-project/docling-serve/issues/773)) ([`9214911`](https://github.com/docling-project/docling-serve/commit/9214911907205dd07d26f9527afe96e90e0ce953))
* **ui:** Show chunks outputs in the results ([#749](https://github.com/docling-project/docling-serve/issues/749)) ([`332acab`](https://github.com/docling-project/docling-serve/commit/332acab10ce28a2ce3a328a23d7e4ed92affa378))

### Documentation

* Correct expansion of MCP in server guide ([#750](https://github.com/docling-project/docling-serve/issues/750)) ([`f32ae30`](https://github.com/docling-project/docling-serve/commit/f32ae30836a1ebcad315e38907804f6848f7e289))
* Use HTTPS for ROCm clone instructions ([#752](https://github.com/docling-project/docling-serve/issues/752)) ([`a50b5dc`](https://github.com/docling-project/docling-serve/commit/a50b5dcdb6ef273310d7922324f4f9695616baba))

### Docling libraries included in this release:
- docling-core 2.108.0
- docling-ibm-models 4.0.4
- docling-jobkit 3.10.0
- docling-mcp 3.5.1
- docling-parse 7.27.1
- docling-serve 1.39.0
- docling-slim 2.152.0

## [v1.38.2](https://github.com/docling-project/docling-serve/releases/tag/v1.38.2) - 2026-10-27

### Fix

* Widen dependency ranges to allow latest versions ([#746](https://github.com/docling-project/docling-serve/issues/746)) ([`b063079`](https://github.com/docling-project/docling-serve/commit/b0630797f4c3d7485eabc6ad4e8cd7ebbb38e4c3))
* Enforce max_sources_per_request on the chunk endpoints ([#744](https://github.com/docling-project/docling-serve/issues/744)) ([`4b0bd7b`](https://github.com/docling-project/docling-serve/commit/4b0bd7b55d3a5e6c2146d3bcb70271dfa702d20c))

### Docling libraries included in this release:
- docling-core 2.104.0
- docling-ibm-models 4.0.4
- docling-jobkit 3.9.1
- docling-mcp 3.3.0
- docling-parse 7.23.0
- docling-serve 1.38.2
- docling-slim 2.142.1

## [v1.38.1](https://github.com/docling-project/docling-serve/releases/tag/v1.38.1) - 2026-10-23

### Fix

* Pinned docling fix release ([#742](https://github.com/docling-project/docling-serve/issues/742)) ([`10e41b9`](https://github.com/docling-project/docling-serve/commit/10e41b9727c0bdad0d8a7e8e98dab1bd2e5c3c4e))

### Docling libraries included in this release:
- docling-core 2.104.0
- docling-ibm-models 4.0.4
- docling-jobkit 3.9.1
- docling-mcp 3.3.0
- docling-parse 7.23.0
- docling-serve 1.38.1
- docling-slim 2.142.1

## [v1.38.0](https://github.com/docling-project/docling-serve/releases/tag/v1.38.0) - 2026-10-22

### Feature

* Bump docling-jobkit to 3.9.1, expose RQ Redis health check interval ([#735](https://github.com/docling-project/docling-serve/issues/735)) ([`87432c4`](https://github.com/docling-project/docling-serve/commit/87432c4d42bc7582e96a582a17a328ea63682e81))
* Honor Accept-Docling-Document-Version on convert endpoints ([#679](https://github.com/docling-project/docling-serve/issues/679)) ([`7c10de4`](https://github.com/docling-project/docling-serve/commit/7c10de4e97ef62d91c9dccfbc50ca28873d2c068))

### Fix

* Updated dependencies ([#737](https://github.com/docling-project/docling-serve/issues/737)) ([`ca67c40`](https://github.com/docling-project/docling-serve/commit/ca67c40847d2587beadda618882651deac5bda72))
* **ray:** Serve tenant metrics from a background snapshot on one pod ([#730](https://github.com/docling-project/docling-serve/issues/730)) ([`c4784be`](https://github.com/docling-project/docling-serve/commit/c4784be5bdc3d992f730535bd13414b9bcb0e482))

### Docling libraries included in this release:
- docling-core 2.104.0
- docling-ibm-models 4.0.4
- docling-jobkit 3.9.1
- docling-mcp 3.3.0
- docling-parse 7.23.0
- docling-serve 1.38.0
- docling-slim 2.142.0

## [v1.37.0](https://github.com/docling-project/docling-serve/releases/tag/v1.37.0) - 2026-10-13

### Feature

* Update deps, expose new jobkit settings ([#725](https://github.com/docling-project/docling-serve/issues/725)) ([`d59e3f1`](https://github.com/docling-project/docling-serve/commit/d59e3f137024bbadcd1f511a6da3b3f64fe90aff))

### Fix

* Point default_code_formula_preset at a real Docling preset ([#721](https://github.com/docling-project/docling-serve/issues/721)) ([`7e77b29`](https://github.com/docling-project/docling-serve/commit/7e77b2947cf2e9e1c6c9ded3eeb13ecd150d9c59))
* **policy:** Keep custom OCR presets selectable ([#723](https://github.com/docling-project/docling-serve/issues/723)) ([`46eb541`](https://github.com/docling-project/docling-serve/commit/46eb5419f00d8276bb8972bb3ce49a3646f0f130))

### Documentation

* Add the example config files referenced in the configuration docs ([#724](https://github.com/docling-project/docling-serve/issues/724)) ([`3a7d4ca`](https://github.com/docling-project/docling-serve/commit/3a7d4ca4f4578663c907a22a5bbd13e8f3b440a4))

### Docling libraries included in this release:
- docling-core 2.101.1
- docling-ibm-models 4.0.3
- docling-jobkit 3.8.2
- docling-mcp 3.3.0
- docling-parse 7.22.3
- docling-serve 1.37.0
- docling-slim 2.138.0

## [v1.36.0](https://github.com/docling-project/docling-serve/releases/tag/v1.36.0) - 2026-10-01

### Feature

* New visualization components ([#717](https://github.com/docling-project/docling-serve/issues/717)) ([`4c9f57c`](https://github.com/docling-project/docling-serve/commit/4c9f57cc5e4536abcad8035a66d9a8a5c75002d5))
* **ui:** Build new UI capturing all the new docling-serve features ([#714](https://github.com/docling-project/docling-serve/issues/714)) ([`a8458e1`](https://github.com/docling-project/docling-serve/commit/a8458e111d1bc686a0a4a2572df38ea956b72826))

### Fix

* Updated dependencies ([#719](https://github.com/docling-project/docling-serve/issues/719)) ([`adc7a38`](https://github.com/docling-project/docling-serve/commit/adc7a38d90437559bb0fd918408fef5bcc2aef65))

### Docling libraries included in this release:
- docling-core 2.99.0
- docling-ibm-models 4.0.3
- docling-jobkit 3.8.1
- docling-mcp 3.2.1
- docling-parse 7.22.1
- docling-serve 1.36.0
- docling-slim 2.132.0

## [v1.35.0](https://github.com/docling-project/docling-serve/releases/tag/v1.35.0) - 2026-09-23

### Feature

* Chart extraction runtimes ([#706](https://github.com/docling-project/docling-serve/issues/706)) ([`d28827d`](https://github.com/docling-project/docling-serve/commit/d28827d02a0cc18192491f98966da6ced4a66903))
* **metrics:** Expose RQ queue waiting time via OTLP ([#711](https://github.com/docling-project/docling-serve/issues/711)) ([`98ebc9e`](https://github.com/docling-project/docling-serve/commit/98ebc9ed40321e7c67f9dabe1c79ea8b4e23ada8))
* Allow RQ workers to drain multiple queues in priority order ([#710](https://github.com/docling-project/docling-serve/issues/710)) ([`6f6efe2`](https://github.com/docling-project/docling-serve/commit/6f6efe2d008397327aefe322525b3118e3835459))
* Add enable_api_docs and serve /metrics only with the Prometheus export ([#707](https://github.com/docling-project/docling-serve/issues/707)) ([`96c78d7`](https://github.com/docling-project/docling-serve/commit/96c78d70205314163fff966625c048b6adf5a6f5))

### Fix

* Remove deprecated openapi-3 endpoint ([#712](https://github.com/docling-project/docling-serve/issues/712)) ([`14202bf`](https://github.com/docling-project/docling-serve/commit/14202bf58e72d9ef6cb0609a41e6f00f8e439792))

### Docling libraries included in this release:
- docling-core 2.98.0
- docling-ibm-models 4.0.3
- docling-jobkit 3.8.0
- docling-mcp 3.2.0
- docling-parse 7.21.0
- docling-serve 1.35.0
- docling-slim 2.130.0

## [v1.34.0](https://github.com/docling-project/docling-serve/releases/tag/v1.34.0) - 2026-09-17

### Feature

* Adds ray application level metrics support ([#688](https://github.com/docling-project/docling-serve/issues/688)) ([`c3becab`](https://github.com/docling-project/docling-serve/commit/c3becab066875874abf896f25e8bc59835fab19e))

### Fix

* **notifier:** Drop tasks the orchestrator no longer tracks ([#700](https://github.com/docling-project/docling-serve/issues/700)) ([`0207eb9`](https://github.com/docling-project/docling-serve/commit/0207eb9497c7d3b1b0bbf8cf3ad89c31a4e6ac35))

### Docling libraries included in this release:
- docling-core 2.97.0
- docling-ibm-models 4.0.2
- docling-jobkit 3.7.0
- docling-mcp 3.2.0
- docling-parse 7.20.0
- docling-serve 1.34.0
- docling-slim 2.128.0

## [v1.33.0](https://github.com/docling-project/docling-serve/releases/tag/v1.33.0) - 2026-09-15

### Feature

* Adds support for 'region' in s3 coordinates ([#694](https://github.com/docling-project/docling-serve/issues/694)) ([`db76b6f`](https://github.com/docling-project/docling-serve/commit/db76b6fad767110012fd99e128331b2c0b27e492))

### Fix

* **form:** Keep model_fields_set truthful on the multipart endpoints (#674) ([#680](https://github.com/docling-project/docling-serve/issues/680)) ([`dba2122`](https://github.com/docling-project/docling-serve/commit/dba2122371fc96d37136b0943e7711ad1b9accf7))
* **ui:** Preserve the Enable OCR selection in conversion requests ([#691](https://github.com/docling-project/docling-serve/issues/691)) ([`773be82`](https://github.com/docling-project/docling-serve/commit/773be82ee84d564ded1b0205a099031c0a54c40b))

### Docling libraries included in this release:
- docling-core 2.96.1
- docling-ibm-models 4.0.2
- docling-jobkit 3.6.0
- docling-mcp 3.2.0
- docling-parse 7.19.1
- docling-serve 1.33.0
- docling-slim 2.127.0

## [v1.32.0](https://github.com/docling-project/docling-serve/releases/tag/v1.32.0) - 2026-09-01

### Feature

* Add Azure Blob presigned artifact storage ([#655](https://github.com/docling-project/docling-serve/issues/655)) ([`b2d1aea`](https://github.com/docling-project/docling-serve/commit/b2d1aea3f2a7a512f91e0b99257373f6ab333934))

### Fix

* **cli:** Let --artifacts-path/--enable-ui reach the uvicorn subprocess ([#686](https://github.com/docling-project/docling-serve/issues/686)) ([`bcc5624`](https://github.com/docling-project/docling-serve/commit/bcc562419d3222a1ae5b64a6adac0fa2cf896a93))

### Docling libraries included in this release:
- docling-core 2.93.0
- docling-ibm-models 4.0.1
- docling-jobkit 3.5.0
- docling-mcp 3.2.0
- docling-parse 7.16.0
- docling-serve 1.32.0
- docling-slim 2.124.0

## [v1.31.0](https://github.com/docling-project/docling-serve/releases/tag/v1.31.0) - 2026-08-20

### Feature

* Expose the RQ job timeout as DOCLING_SERVE_ENG_RQ_JOB_TIMEOUT ([#681](https://github.com/docling-project/docling-serve/issues/681)) ([`9b0ac2f`](https://github.com/docling-project/docling-serve/commit/9b0ac2f9c72419d7a02a848c93738fcdb910dad3))

### Fix

* Return 422 instead of 500 for invalid options on the multipart endpoints ([#672](https://github.com/docling-project/docling-serve/issues/672)) ([`02016c5`](https://github.com/docling-project/docling-serve/commit/02016c52ab966315a7f5d28a481b48bca1605f80))
* Update locked deps ([#683](https://github.com/docling-project/docling-serve/issues/683)) ([`51a07ed`](https://github.com/docling-project/docling-serve/commit/51a07ed1ac54c4f36ea66a59ef39a0f2345ede6b))

### Docling libraries included in this release:
- docling-core 2.92.0
- docling-ibm-models 3.14.0
- docling-jobkit 3.4.0
- docling-mcp 3.1.0
- docling-parse 7.15.0
- docling-serve 1.31.0
- docling-slim 2.121.0

## [v1.30.0](https://github.com/docling-project/docling-serve/releases/tag/v1.30.0) - 2026-08-07

### Feature

* **UI:** Expose PDF heading-level inference ([#662](https://github.com/docling-project/docling-serve/issues/662)) ([`870dfbb`](https://github.com/docling-project/docling-serve/commit/870dfbb514d403aa3025ea46b26606d8f68293b0))
* **deps:** Docling v2.118.0 (new backends, new options for headers hierarchy and fixes), docling-jobkit v3.3.0 (new connectors) ([#669](https://github.com/docling-project/docling-serve/issues/669)) ([`f49ba1c`](https://github.com/docling-project/docling-serve/commit/f49ba1cbaf638685d849c3c46c6e1ca088df0acd))
* Add callbacks for file formdata ([#668](https://github.com/docling-project/docling-serve/issues/668)) ([`6c49d95`](https://github.com/docling-project/docling-serve/commit/6c49d956c023556115b07e03778341083d413922))

### Fix

* Correct document counter from connectors ([#671](https://github.com/docling-project/docling-serve/issues/671)) ([`7a1d643`](https://github.com/docling-project/docling-serve/commit/7a1d643486180a5a65e764b5a21170519743714f))
* New transformers for linux ([#670](https://github.com/docling-project/docling-serve/issues/670)) ([`ca4d676`](https://github.com/docling-project/docling-serve/commit/ca4d67600b3e42a3e912f1489a78117f6ccadf00))

### Docling libraries included in this release:
- docling-core 2.91.0
- docling-ibm-models 3.13.3
- docling-jobkit 3.3.0
- docling-mcp 3.0.0
- docling-parse 7.10.0
- docling-serve 1.30.0
- docling-slim 2.118.0

## [v1.29.0](https://github.com/docling-project/docling-serve/releases/tag/v1.29.0) - 2026-07-30

### Feature

* Support for new chunking options and multiple targets ([#664](https://github.com/docling-project/docling-serve/issues/664)) ([`8bc09de`](https://github.com/docling-project/docling-serve/commit/8bc09deeeaa919923d33ab67ff27705ce4ce492a))

### Docling libraries included in this release:
- docling-core 2.88.0
- docling-ibm-models 3.13.3
- docling-jobkit 3.2.0
- docling-mcp 2.2.1
- docling-parse 7.8.1
- docling-serve 1.29.0
- docling-slim 2.117.0

## [v1.28.0](https://github.com/docling-project/docling-serve/releases/tag/v1.28.0) - 2026-07-27

### Feature

* Support plugin-defined connector sources and targets ([#660](https://github.com/docling-project/docling-serve/issues/660)) ([`a62ec9b`](https://github.com/docling-project/docling-serve/commit/a62ec9b0e89f8e5e06e53b73e8314401d069f4d1))

### Fix

* Support for file inputs in single convert endpoints ([#663](https://github.com/docling-project/docling-serve/issues/663)) ([`f70eb06`](https://github.com/docling-project/docling-serve/commit/f70eb06e157043721816e4ed2a49bc1b65bb5aca))
* **CLI:** Docling version resolution ([#659](https://github.com/docling-project/docling-serve/issues/659)) ([`cc3fca4`](https://github.com/docling-project/docling-serve/commit/cc3fca47490762c5f674c498a6621bd22a40c4bd))
* Add missing format-opendocument extra for OpenDocument support ([#658](https://github.com/docling-project/docling-serve/issues/658)) ([`36a5f07`](https://github.com/docling-project/docling-serve/commit/36a5f07d5286bd1bc7bb1dee89d46cb8ee4be882))

### Docling libraries included in this release:
- docling-core 2.87.1
- docling-ibm-models 3.13.3
- docling-jobkit 3.0.0
- docling-mcp 2.1.0
- docling-parse 7.8.1
- docling-serve 1.28.0
- docling-slim 2.115.0

## [v1.27.0](https://github.com/docling-project/docling-serve/releases/tag/v1.27.0) - 2026-07-20

### Feature

* Accept GCS, Azure Blob, and Google Drive sources/targets ([#652](https://github.com/docling-project/docling-serve/issues/652)) ([`1b430ca`](https://github.com/docling-project/docling-serve/commit/1b430caf9ed0f9ff735433ed19f1a9043f222bd8))
* Add allowed_source_types policy control ([#651](https://github.com/docling-project/docling-serve/issues/651)) ([`193b7ce`](https://github.com/docling-project/docling-serve/commit/193b7ce2a1b6d26c6ef2fa58c9a71edc0ff53d70))

### Docling libraries included in this release:
- docling-core 2.87.1
- docling-ibm-models 3.13.3
- docling-jobkit 2.1.0
- docling-mcp 2.1.0
- docling-parse 7.8.1
- docling-serve 1.27.0
- docling-slim 2.113.0

## [v1.26.0](https://github.com/docling-project/docling-serve/releases/tag/v1.26.0) - 2026-06-29

### Feature

* Upgrade deps and remove experimental kfp ([#643](https://github.com/docling-project/docling-serve/issues/643)) ([`3f63843`](https://github.com/docling-project/docling-serve/commit/3f6384301fb0aed6790870a674f29b628895af08))

### Fix

* **metrics:** Expose Ray task-lifecycle counters ([#641](https://github.com/docling-project/docling-serve/issues/641)) ([`4ed7a8c`](https://github.com/docling-project/docling-serve/commit/4ed7a8ce2be06b50fd3544c74f78a7247c4f1b8a))

### Docling libraries included in this release:
- docling-core 2.85.0
- docling-ibm-models 3.13.3
- docling-jobkit 2.0.0
- docling-mcp 2.1.0
- docling-parse 7.2.0
- docling-serve 1.26.0
- docling-slim 2.107.0

## [v1.25.0](https://github.com/docling-project/docling-serve/releases/tag/v1.25.0) - 2026-06-22

### Feature

* Surface confidence on convert response ([#638](https://github.com/docling-project/docling-serve/issues/638)) ([`23ad1ff`](https://github.com/docling-project/docling-serve/commit/23ad1ffceed7ab140073e6d76617c967f379de90))

### Fix

* **ui:** Docling package not found blocking UI ([#640](https://github.com/docling-project/docling-serve/issues/640)) ([`7826d5e`](https://github.com/docling-project/docling-serve/commit/7826d5e76bd48e2d312b02170863b077170158a6))

### Docling libraries included in this release:
- docling-core 2.82.0
- docling-ibm-models 3.13.3
- docling-jobkit 1.23.1
- docling-mcp 2.1.0
- docling-parse 6.2.0
- docling-serve 1.25.0
- docling-slim 2.104.0

## [v1.24.0](https://github.com/docling-project/docling-serve/releases/tag/v1.24.0) - 2026-06-15

### Feature

* Support configurable RQ queue name (#620) ([#621](https://github.com/docling-project/docling-serve/issues/621)) ([`74b5848`](https://github.com/docling-project/docling-serve/commit/74b5848a179ccaee14d9c7195bd04cd12e0d0dbc))

### Fix

* Resolve omitted convert target from server policy ([#635](https://github.com/docling-project/docling-serve/issues/635)) ([`9a4288d`](https://github.com/docling-project/docling-serve/commit/9a4288de866336cee4a31a099f198507dd0e17ef))
* Construct s3_presigned_config in RQ worker entrypoint ([#634](https://github.com/docling-project/docling-serve/issues/634)) ([`eb2f35c`](https://github.com/docling-project/docling-serve/commit/eb2f35c74ea9fbc03529493ae01079a237ed27e4))

### Docling libraries included in this release:
- docling-core 2.82.0
- docling-ibm-models 3.13.3
- docling-jobkit 1.23.1
- docling-mcp 2.1.0
- docling-parse 6.2.0
- docling-serve 1.24.0
- docling-slim 2.102.2

## [v1.23.0](https://github.com/docling-project/docling-serve/releases/tag/v1.23.0) - 2026-06-12

### Feature

* Add settings for coordinator and converter max_replicas_per_node ([#629](https://github.com/docling-project/docling-serve/issues/629)) ([`b67600e`](https://github.com/docling-project/docling-serve/commit/b67600ee99a2e841b7bd8d719fbb770152d338b3))

### Fix

* Updated dependencies ([#632](https://github.com/docling-project/docling-serve/issues/632)) ([`21a3c02`](https://github.com/docling-project/docling-serve/commit/21a3c0279758fb6a929fcae10fc90afed3689c5f))
* Correctly allow floating values for target_requests_per_replica ([#631](https://github.com/docling-project/docling-serve/issues/631)) ([`1b12f00`](https://github.com/docling-project/docling-serve/commit/1b12f002e623da296a27f06de18ff92131e25a36))
* Enforce tenant ownership on task read endpoints ([#628](https://github.com/docling-project/docling-serve/issues/628)) ([`7a1eaac`](https://github.com/docling-project/docling-serve/commit/7a1eaac1dcaed6758dba84328249a4c594bca646))
* Supervise orchestrator queue processor and harden WebSocket status push ([#630](https://github.com/docling-project/docling-serve/issues/630)) ([`7c04b5d`](https://github.com/docling-project/docling-serve/commit/7c04b5d9a1bb7e5dbc72d751b6432ac60a7cab9d))

### Docling libraries included in this release:
- docling-core 2.82.0
- docling-ibm-models 3.13.3
- docling-jobkit 1.23.0
- docling-mcp 2.1.0
- docling-parse 6.2.0
- docling-serve 1.23.0
- docling-slim 2.102.1

## [v1.22.1](https://github.com/docling-project/docling-serve/releases/tag/v1.22.1) - 2026-06-11

### Fix

* Normalize include_images options when using image_export_mode `placeholder` ([#626](https://github.com/docling-project/docling-serve/issues/626)) ([`ed99827`](https://github.com/docling-project/docling-serve/commit/ed998270730172801e05a1862623cf1aca170869))

### Docling libraries included in this release:
- docling-core 2.81.0
- docling-ibm-models 3.13.3
- docling-jobkit 1.22.0
- docling-mcp 2.1.0
- docling-parse 6.2.0
- docling-serve 1.22.1
- docling-slim 2.101.0

## [v1.22.0](https://github.com/docling-project/docling-serve/releases/tag/v1.22.0) - 2026-06-09

### Feature

* Add config and policy for `allowed_target_types` ([#625](https://github.com/docling-project/docling-serve/issues/625)) ([`95039ce`](https://github.com/docling-project/docling-serve/commit/95039ce0e0446a7413897f23fb9f0e4e5740e2be))
* Add PreSignedUrlTarget, batch convert endpoint and improved failure handling ([#623](https://github.com/docling-project/docling-serve/issues/623)) ([`14b6c08`](https://github.com/docling-project/docling-serve/commit/14b6c081d8c7fc5a771544fa6c0340de0662e6bd))

### Docling libraries included in this release:
- docling-core 2.79.0
- docling-ibm-models 3.13.3
- docling-jobkit 1.21.0
- docling-mcp 2.1.0
- docling-parse 6.2.0
- docling-serve 1.22.0
- docling-slim 2.99.0

## [v1.21.0](https://github.com/docling-project/docling-serve/releases/tag/v1.21.0) - 2026-06-01

### Feature

* Upgrade docling deps [docling-parse v6, etc] ([#619](https://github.com/docling-project/docling-serve/issues/619)) ([`10d2f02`](https://github.com/docling-project/docling-serve/commit/10d2f0250b0239e7e509a9c230a78607bd70df81))
* Add support for ROCm 7.2 ([#618](https://github.com/docling-project/docling-serve/issues/618)) ([`b9cb2b3`](https://github.com/docling-project/docling-serve/commit/b9cb2b382c2b7ee9fff46e26cdc0dc7f92534588))
* Add JSON logging and request header propagation ([#617](https://github.com/docling-project/docling-serve/issues/617)) ([`eca11a9`](https://github.com/docling-project/docling-serve/commit/eca11a93fddd64b001a4f3bdedb234b62807df29))

### Docling libraries included in this release:
- docling 2.96.1
- docling-core 2.78.0
- docling-ibm-models 3.13.2
- docling-jobkit 1.20.1
- docling-mcp 2.0.1
- docling-parse 6.2.0
- docling-serve 1.21.0
- docling-slim 2.96.1

## [v1.20.0](https://github.com/docling-project/docling-serve/releases/tag/v1.20.0) - 2026-05-21

### Feature

* Expose docs metadata in callbacks ([#612](https://github.com/docling-project/docling-serve/issues/612)) ([`ca1cc9f`](https://github.com/docling-project/docling-serve/commit/ca1cc9f525ae405c260e02d26a8ff63128f81e66))

### Documentation

* Fix docker pull README.md example ([#603](https://github.com/docling-project/docling-serve/issues/603)) ([`75a35ec`](https://github.com/docling-project/docling-serve/commit/75a35ecd49e16a11ac59801bd3cccd73d2106fe3))

### Docling libraries included in this release:
- docling 2.95.0
- docling-core 2.77.0
- docling-ibm-models 3.13.2
- docling-jobkit 1.20.0
- docling-mcp 2.0.1
- docling-parse 5.11.0
- docling-serve 1.20.0
- docling-slim 2.95.0

## [v1.19.0](https://github.com/docling-project/docling-serve/releases/tag/v1.19.0) - 2026-05-20

### Feature

* Control error detail of public API responses ([#609](https://github.com/docling-project/docling-serve/issues/609)) ([`55dab06`](https://github.com/docling-project/docling-serve/commit/55dab0694f0d83be1cd60295f8fbd415639cb904))
* Support for server side page slicing and concurrency for long PDFs ([#585](https://github.com/docling-project/docling-serve/issues/585)) ([`df28b48`](https://github.com/docling-project/docling-serve/commit/df28b484dd157e788074f3fc465a3e47cfc551ba))

### Documentation

* **security:** Add GitHub Private Vulnerability Reporting ([#601](https://github.com/docling-project/docling-serve/issues/601)) ([`3bddacc`](https://github.com/docling-project/docling-serve/commit/3bddacc81422c5bcccb9d5a4ded7e9ac7d558bce))

### Docling libraries included in this release:
- docling 2.94.0
- docling-core 2.77.0
- docling-ibm-models 3.13.2
- docling-jobkit 1.19.1
- docling-mcp 2.0.1
- docling-parse 5.11.0
- docling-serve 1.19.0
- docling-slim 2.94.0

## [v1.18.0](https://github.com/docling-project/docling-serve/releases/tag/v1.18.0) - 2026-05-07

### Feature

* Update docling dependencies ([#599](https://github.com/docling-project/docling-serve/issues/599)) ([`c1a3e31`](https://github.com/docling-project/docling-serve/commit/c1a3e3159d1f8225883368ae4ad2f33fa6f99b90))

### Fix

* Fail server launch if the config file is bogus ([#598](https://github.com/docling-project/docling-serve/issues/598)) ([`c5a4332`](https://github.com/docling-project/docling-serve/commit/c5a43320e6d24afea4acdccb23aeb2ffb3196710))

### Docling libraries included in this release:
- docling 2.93.0
- docling-core 2.74.1
- docling-ibm-models 3.13.2
- docling-jobkit 1.18.1
- docling-mcp 1.3.4
- docling-parse 5.10.1
- docling-serve 1.18.0
- docling-slim 2.93.0

## [v1.17.0](https://github.com/docling-project/docling-serve/releases/tag/v1.17.0) - 2026-04-24

### Feature

* Docling v2.91.0 upgrade and other deps ([#589](https://github.com/docling-project/docling-serve/issues/589)) ([`babb6ea`](https://github.com/docling-project/docling-serve/commit/babb6ea404209906be128d0f748566d04cb4608f))
* **ray:** Add control for graceful shutdown timeout of actors and improved dispatcher ([#584](https://github.com/docling-project/docling-serve/issues/584)) ([`2a1e8c2`](https://github.com/docling-project/docling-serve/commit/2a1e8c2a5a0a65b9efc4f47df535a01a4f2a9a5b))
* Move client SDK to docling ([#575](https://github.com/docling-project/docling-serve/issues/575)) ([`683eeca`](https://github.com/docling-project/docling-serve/commit/683eecae3e2d503e05d3c106fd169164db1cbe5d))

### Fix

* Ray dispatcher improvements ([#579](https://github.com/docling-project/docling-serve/issues/579)) ([`7991c05`](https://github.com/docling-project/docling-serve/commit/7991c05698c1ee5de2edd6f8a3906366c16e2160))

### Docling libraries included in this release:
- docling 2.91.0
- docling-core 2.74.1
- docling-ibm-models 3.13.2
- docling-jobkit 1.18.0
- docling-mcp 1.3.4
- docling-parse 5.10.0
- docling-serve 1.17.0

## [v1.16.1](https://github.com/docling-project/docling-serve/releases/tag/v1.16.1) - 2026-04-09

### Fix

* Downgrade torch for linux arm64 compatibility ([#572](https://github.com/docling-project/docling-serve/issues/572)) ([`590394e`](https://github.com/docling-project/docling-serve/commit/590394efde6a7cae05fb16959f002059bfb2091f))

### Docling libraries included in this release:
- docling 2.85.0
- docling-core 2.72.0
- docling-ibm-models 3.13.0
- docling-jobkit 1.16.0
- docling-mcp 1.3.4
- docling-parse 5.8.0
- docling-serve 1.16.1

## [v1.16.0](https://github.com/docling-project/docling-serve/releases/tag/v1.16.0) - 2026-04-08

### Feature

* Experimental client SDK ([#571](https://github.com/docling-project/docling-serve/issues/571)) ([`c02d9f1`](https://github.com/docling-project/docling-serve/commit/c02d9f1c46fc20d6f1ba9279667e62cdeebc3ef4))
* Add table structure preset configuration and extend manager settings ([#569](https://github.com/docling-project/docling-serve/issues/569)) ([`38c12ef`](https://github.com/docling-project/docling-serve/commit/38c12ef52ba6ff559465f8af80716ab58967718a))
* Expose max_ongoing_requests per ray-serve replica ([#562](https://github.com/docling-project/docling-serve/issues/562)) ([`e2e86bf`](https://github.com/docling-project/docling-serve/commit/e2e86bf3f4ee5111af4605f6f391649be53ea321))
* Redis connection gating on API server ([#561](https://github.com/docling-project/docling-serve/issues/561)) ([`e17f5c7`](https://github.com/docling-project/docling-serve/commit/e17f5c7a8f6bd680eec6c52dacecc2464c72b8be))
* New ray orchestrator ([#557](https://github.com/docling-project/docling-serve/issues/557)) ([`453db67`](https://github.com/docling-project/docling-serve/commit/453db676ee859f7dce4e1ff8b6b14ee66efdf83e))
* Add callbacks (#3) ([#555](https://github.com/docling-project/docling-serve/issues/555)) ([`ded6ca2`](https://github.com/docling-project/docling-serve/commit/ded6ca2ceb06aa12d45f637ff26acb783398ee6c))

### Fix

* Support dict fields in FormDepends for multipart form data ([#566](https://github.com/docling-project/docling-serve/issues/566)) ([`6a64f95`](https://github.com/docling-project/docling-serve/commit/6a64f9524115085c148f029cd75732e5e30de393))
* Pre-import tesserocr in main thread to avoid cysignals thread error ([#564](https://github.com/docling-project/docling-serve/issues/564)) ([`3f31fa0`](https://github.com/docling-project/docling-serve/commit/3f31fa0a42695d729f476b05606a1fa894b3d385))
* Single-use result deletion via orchestrator lifecycle hooks ([#560](https://github.com/docling-project/docling-serve/issues/560)) ([`92f7f75`](https://github.com/docling-project/docling-serve/commit/92f7f75561b3221ad8525d9852f3dc540d4a5293))

### Docling libraries included in this release:
- docling 2.85.0
- docling-core 2.72.0
- docling-ibm-models 3.13.0
- docling-jobkit 1.16.0
- docling-mcp 1.3.4
- docling-parse 5.8.0
- docling-serve 1.16.0

## [v1.15.1](https://github.com/docling-project/docling-serve/releases/tag/v1.15.1) - 2026-03-26

### Fix

* Docling pypdfium and parser updates ([#553](https://github.com/docling-project/docling-serve/issues/553)) ([`34b9157`](https://github.com/docling-project/docling-serve/commit/34b915773253a00e0a480ac9048e19893912b4ba))

### Docling libraries included in this release:
- docling 2.82.0
- docling-core 2.70.2
- docling-ibm-models 3.12.0
- docling-jobkit 1.14.0
- docling-mcp 1.3.4
- docling-parse 5.6.1
- docling-serve 1.15.1

## [v1.15.0](https://github.com/docling-project/docling-serve/releases/tag/v1.15.0) - 2026-03-23

### Feature

* Update Docling to 2.81.0 ([#547](https://github.com/docling-project/docling-serve/issues/547)) ([`4fe4f4e`](https://github.com/docling-project/docling-serve/commit/4fe4f4ef8443862efa3661ee8645a5ee3b60f17b))
* Add config options for presets and allow yaml config file ([#546](https://github.com/docling-project/docling-serve/issues/546)) ([`7b7a7d9`](https://github.com/docling-project/docling-serve/commit/7b7a7d9543c6db209514d2a02fe77c925c3dc27f))
* Serve metrics on separate port ([#544](https://github.com/docling-project/docling-serve/issues/544)) ([`e2f23de`](https://github.com/docling-project/docling-serve/commit/e2f23de4eac481090c5319e5a47e6aa638f25ab5))
* Ready endpoint for API pods ([#538](https://github.com/docling-project/docling-serve/issues/538)) ([`0276ef1`](https://github.com/docling-project/docling-serve/commit/0276ef1f5afc6e51fd5dc35154d6fb0b1f83af23))

### Fix

* Drop otel metrics for excluded endpoints ([#534](https://github.com/docling-project/docling-serve/issues/534)) ([`6bdb222`](https://github.com/docling-project/docling-serve/commit/6bdb222d7a95d93c3067bd75cdb1d13cebff7bd1))

### Docling libraries included in this release:
- docling 2.81.0
- docling-core 2.70.2
- docling-ibm-models 3.12.0
- docling-jobkit 1.14.0
- docling-mcp 1.3.4
- docling-parse 5.6.0
- docling-serve 1.15.0

## [v1.14.3](https://github.com/docling-project/docling-serve/releases/tag/v1.14.3) - 2026-03-05

### Fix

* Don't skip CustomRQWorker.perform_job() ([#532](https://github.com/docling-project/docling-serve/issues/532)) ([`4ce8143`](https://github.com/docling-project/docling-serve/commit/4ce8143dc87c44b6e6941ec727d97373ce0e099b))

### Docling libraries included in this release:
- docling 2.76.0
- docling-core 2.66.0
- docling-ibm-models 3.11.0
- docling-jobkit 1.13.0
- docling-mcp 1.3.4
- docling-parse 5.4.1
- docling-serve 1.14.3

## [v1.14.2](https://github.com/docling-project/docling-serve/releases/tag/v1.14.2) - 2026-03-04

### Fix

* Remove gc.collect from task status poll ([#529](https://github.com/docling-project/docling-serve/issues/529)) ([`b1b4347`](https://github.com/docling-project/docling-serve/commit/b1b4347b104c47cdd63cca19114becfd3eddddd6))

### Docling libraries included in this release:
- docling 2.76.0
- docling-core 2.66.0
- docling-ibm-models 3.11.0
- docling-jobkit 1.13.0
- docling-mcp 1.3.4
- docling-parse 5.4.1
- docling-serve 1.14.2

## [v1.14.1](https://github.com/docling-project/docling-serve/releases/tag/v1.14.1) - 2026-03-03

### Fix

* Updated dependencies ([#528](https://github.com/docling-project/docling-serve/issues/528)) ([`3ad3bf0`](https://github.com/docling-project/docling-serve/commit/3ad3bf0b7eb05c0c41d6088fbbf8107dec651a0f))
* Prevent stale RQ STARTED from overwriting watchdog FAILURE ([#523](https://github.com/docling-project/docling-serve/issues/523)) ([`f4c42f4`](https://github.com/docling-project/docling-serve/commit/f4c42f4a82c98d2b35260265852ce3e16327aa5a))
* Wire allow_custom_*_config flags from settings to DoclingConverterManagerConfig ([#527](https://github.com/docling-project/docling-serve/issues/527)) ([`0de3b4f`](https://github.com/docling-project/docling-serve/commit/0de3b4fa1c429674de6c565ffeb2ad1e7d4e5b90))

### Docling libraries included in this release:
- docling 2.76.0
- docling-core 2.66.0
- docling-ibm-models 3.11.0
- docling-jobkit 1.13.0
- docling-mcp 1.3.4
- docling-parse 5.4.1
- docling-serve 1.14.1

## [v1.14.0](https://github.com/docling-project/docling-serve/releases/tag/v1.14.0) - 2026-02-25

### Feature

* Update docling - XBRL instance reports, image-classification model family ([#520](https://github.com/docling-project/docling-serve/issues/520)) ([`43856f5`](https://github.com/docling-project/docling-serve/commit/43856f589997ac3916d6ecaf225c0c9b84261972))
* Surface task error messages in status API responses ([#502](https://github.com/docling-project/docling-serve/issues/502)) ([`e1d8ea9`](https://github.com/docling-project/docling-serve/commit/e1d8ea9278c49590833a0c488b31ecd61b876e86))
* Allow setting the redis maximum connections ([#514](https://github.com/docling-project/docling-serve/issues/514)) ([`3462b77`](https://github.com/docling-project/docling-serve/commit/3462b7731c9f73b378ac56d70e84313be7c90601))
* Debugging endpoints with memory details ([#513](https://github.com/docling-project/docling-serve/issues/513)) ([`60bc849`](https://github.com/docling-project/docling-serve/commit/60bc849dd62101d6b61df8d9781d0abbf23ca6ef))

### Fix

* Configure `failure_ttl` for RQ failed jobs ([#519](https://github.com/docling-project/docling-serve/issues/519)) ([`a831796`](https://github.com/docling-project/docling-serve/commit/a83179629e4131a5669b974eaca290649793eba6))
* Zombie task cleanup — reconcile stale RQ/Redis state ([#516](https://github.com/docling-project/docling-serve/issues/516)) ([`853003c`](https://github.com/docling-project/docling-serve/commit/853003cf3b14a763c12fc40cffe13d5e92154b01))
* Reduce memory usage with mimalloc ([#512](https://github.com/docling-project/docling-serve/issues/512)) ([`1667bdf`](https://github.com/docling-project/docling-serve/commit/1667bdfafc6caf6200c086758a598d50d675d49b))
* Snapshot dict/set iterations in WebsocketNotifier to prevent RuntimeError ([#511](https://github.com/docling-project/docling-serve/issues/511)) ([`dfec81c`](https://github.com/docling-project/docling-serve/commit/dfec81c00a5c3ab25843fed505b5b6cf902b0868))

### Docling libraries included in this release:
- docling 2.75.0
- docling-core 2.65.2
- docling-ibm-models 3.11.0
- docling-jobkit 1.12.1
- docling-mcp 1.3.4
- docling-parse 5.4.0
- docling-serve 1.14.0

## [v1.13.1](https://github.com/docling-project/docling-serve/releases/tag/v1.13.1) - 2026-02-23

### Fix

* Parsing of pdf with invalid uri annotations (docling-core pinned lock) ([#510](https://github.com/docling-project/docling-serve/issues/510)) ([`68b7175`](https://github.com/docling-project/docling-serve/commit/68b7175ec8baf490aaf3fddd2be221f854e7a7da))
* Arm64 image for CUDA 12.8 ([#508](https://github.com/docling-project/docling-serve/issues/508)) ([`5a814d7`](https://github.com/docling-project/docling-serve/commit/5a814d779768af16471ede993d75edd31b80bb9c))

### Docling libraries included in this release:
- docling 2.74.0
- docling-core 2.65.2
- docling-ibm-models 3.11.0
- docling-jobkit 1.11.0
- docling-mcp 1.3.4
- docling-parse 5.3.2
- docling-serve 1.13.1

## [v1.13.0](https://github.com/docling-project/docling-serve/releases/tag/v1.13.0) - 2026-02-18

### Feature

* New docling parse, model inference engines and presets ([#499](https://github.com/docling-project/docling-serve/issues/499)) ([`b4800c5`](https://github.com/docling-project/docling-serve/commit/b4800c50f28a9420136ce0ff1cd545d827bdf66f))
* Distribute linux arm64 images and update cuda versions ([#496](https://github.com/docling-project/docling-serve/issues/496)) ([`c590cb4`](https://github.com/docling-project/docling-serve/commit/c590cb42e16c6aa98a2d35194e896c6c12cfb787))
* Add DOCLING_SERVE_LOG_LEVEL environment variable support ([#482](https://github.com/docling-project/docling-serve/issues/482)) ([`1508f1c`](https://github.com/docling-project/docling-serve/commit/1508f1c762f7e7d0c7c3db1142c544b586815e0d))

### Fix

* Prevent WebsocketNotifier crash when task has no subscribers ([#498](https://github.com/docling-project/docling-serve/issues/498)) ([`bec4bf0`](https://github.com/docling-project/docling-serve/commit/bec4bf01809c02281983e745a973f9877ccf7101))
* HybridChunkerOptions being used for hierarchical chunking ([#492](https://github.com/docling-project/docling-serve/issues/492)) ([`19f659c`](https://github.com/docling-project/docling-serve/commit/19f659cb30d4dda6e92d3151505b387d0b0b3ba6))

### Docling libraries included in this release:
- docling 2.74.0
- docling-core 2.65.1
- docling-ibm-models 3.11.0
- docling-jobkit 1.11.0
- docling-mcp 1.3.4
- docling-parse 5.3.2
- docling-serve 1.13.0

## [v1.12.0](https://github.com/docling-project/docling-serve/releases/tag/v1.12.0) - 2026-02-06

### Feature

* Updates for chart extraction functionality ([#491](https://github.com/docling-project/docling-serve/issues/491)) ([`7e461b1`](https://github.com/docling-project/docling-serve/commit/7e461b115bb66ddd1628372e09b40669138bd3e4))

### Docling libraries included in this release:
- docling 2.72.0
- docling-core 2.63.0
- docling-ibm-models 3.11.0
- docling-jobkit 1.10.1
- docling-mcp 1.3.4
- docling-parse 4.7.3
- docling-serve 1.12.0

## [v1.11.0](https://github.com/docling-project/docling-serve/releases/tag/v1.11.0) - 2026-01-28

### Feature

* Updated Docling with new features and dependencies updates ([#476](https://github.com/docling-project/docling-serve/issues/476)) ([`cfe747f`](https://github.com/docling-project/docling-serve/commit/cfe747fbfcb44fe74502dc4d6a7662265a9567da))

### Fix

* New docling-jobkit with memory fixes for RQ ([#479](https://github.com/docling-project/docling-serve/issues/479)) ([`8885993`](https://github.com/docling-project/docling-serve/commit/8885993a89e28416c096f63cc96f314b0ebdfe04))

### Docling libraries included in this release:
- docling 2.70.0
- docling-core 2.61.0
- docling-ibm-models 3.11.0
- docling-jobkit 1.9.0
- docling-mcp 1.3.4
- docling-parse 4.7.3
- docling-serve 1.11.0

## [v1.10.0](https://github.com/docling-project/docling-serve/releases/tag/v1.10.0) - 2026-01-13

### Feature

* OpenTelemetry support for traces and metrics ([#456](https://github.com/docling-project/docling-serve/issues/456)) ([`416312a`](https://github.com/docling-project/docling-serve/commit/416312a41b04f184a9b8bd37d8a4db9a2dfa1014))
* Make RQ results_ttl configurable ([#460](https://github.com/docling-project/docling-serve/issues/460)) ([`c57dd51`](https://github.com/docling-project/docling-serve/commit/c57dd51c4d5c05515e0fe160b237197bac0d668b))

### Fix

* Cleanup error prints ([#470](https://github.com/docling-project/docling-serve/issues/470)) ([`c59b771`](https://github.com/docling-project/docling-serve/commit/c59b77151d265d54c6c1f65ebfb16ca185a04b7f))
* Update dependencies ([#469](https://github.com/docling-project/docling-serve/issues/469)) ([`8eddd58`](https://github.com/docling-project/docling-serve/commit/8eddd589bb82787130015a976592fff2dddc77c6))
* Race condition in Gradio UI task result retrieval ([#454](https://github.com/docling-project/docling-serve/issues/454)) ([`a179338`](https://github.com/docling-project/docling-serve/commit/a179338c785ef9b84696f41b7ab2f2cafe80973d))

### Docling libraries included in this release:
- docling 2.67.0
- docling-core 2.59.0
- docling-ibm-models 3.10.3
- docling-jobkit 1.8.1
- docling-mcp 1.3.3
- docling-parse 4.7.2
- docling-serve 1.10.0

## [v1.9.0](https://github.com/docling-project/docling-serve/releases/tag/v1.9.0) - 2025-11-24

### Feature

* Version endpoint ([#442](https://github.com/docling-project/docling-serve/issues/442)) ([`2c23f65`](https://github.com/docling-project/docling-serve/commit/2c23f65507d7699694debd7faa0de840ef2d2cb7))

### Fix

* Dependencies updates – Docling 2.63.0 ([#443](https://github.com/docling-project/docling-serve/issues/443)) ([`e437e83`](https://github.com/docling-project/docling-serve/commit/e437e830c956f9a76cd0c62faf9add0231992548))

### Docling libraries included in this release:
- docling 2.63.0
- docling-core 2.52.0
- docling-ibm-models 3.10.2
- docling-jobkit 1.8.0
- docling-mcp 1.3.3
- docling-parse 4.7.1
- docling-serve 1.9.0

## [v1.8.0](https://github.com/docling-project/docling-serve/releases/tag/v1.8.0) - 2025-10-31

### Feature

* Docling with new standard pipeline with threading ([#428](https://github.com/docling-project/docling-serve/issues/428)) ([`bf132a3`](https://github.com/docling-project/docling-serve/commit/bf132a3c3e615ddbe624841ea5b3a98593c00654))

### Documentation

* Expand automatic docs to nested objects. More complete usage docs. ([#426](https://github.com/docling-project/docling-serve/issues/426)) ([`35319b0`](https://github.com/docling-project/docling-serve/commit/35319b0da793a2a1a434fd2b60b7632e10ecced3))
* Add docs for docling parameters like performance and debug ([#424](https://github.com/docling-project/docling-serve/issues/424)) ([`f3957ae`](https://github.com/docling-project/docling-serve/commit/f3957aeb577097121fe9d0d21f75a50643f03369))

### Docling libraries included in this release:
- docling 2.60.0
- docling-core 2.50.0
- docling-ibm-models 3.10.2
- docling-jobkit 1.8.0
- docling-mcp 1.3.2
- docling-parse 4.7.0
- docling-serve 1.8.0

## [v1.7.2](https://github.com/docling-project/docling-serve/releases/tag/v1.7.2) - 2025-10-30

### Fix

* Update locked dependencies. Docling fixes, Expose temperature parameter for vlm models ([#423](https://github.com/docling-project/docling-serve/issues/423)) ([`e9b4140`](https://github.com/docling-project/docling-serve/commit/e9b41406c4116ff79a212877ff6484a1151e144d))
* Temporary constrain fastapi version ([#418](https://github.com/docling-project/docling-serve/issues/418)) ([`7bf2e7b`](https://github.com/docling-project/docling-serve/commit/7bf2e7b366470e0cf1c4900df7c84becd6a96991))

### Docling libraries included in this release:
- docling 2.59.0
- docling-core 2.50.0
- docling-ibm-models 3.10.2
- docling-jobkit 1.7.1
- docling-mcp 1.3.2
- docling-parse 4.7.0
- docling-serve 1.7.2

## [v1.7.1](https://github.com/docling-project/docling-serve/releases/tag/v1.7.1) - 2025-10-22

### Fix

* Upgrade dependencies ([#417](https://github.com/docling-project/docling-serve/issues/417)) ([`97613a1`](https://github.com/docling-project/docling-serve/commit/97613a19748e8c152db4a0f62b5a57fca807a33a))
* Makes task status shared across multiple instances in RQ mode, resolves #378 ([#415](https://github.com/docling-project/docling-serve/issues/415)) ([`0961f2c`](https://github.com/docling-project/docling-serve/commit/0961f2c57425859c76130da3ea8a871d65df4b26))
* `DOCLING_SERVE_SYNC_POLL_INTERVAL` controls the synchronous polling time ([#413](https://github.com/docling-project/docling-serve/issues/413)) ([`0f274ab`](https://github.com/docling-project/docling-serve/commit/0f274ab135a9bb41accd05db3c12a9dcce220ad9))

### Documentation

* Generate usage.md automatically ([#340](https://github.com/docling-project/docling-serve/issues/340)) ([`9672f31`](https://github.com/docling-project/docling-serve/commit/9672f310b1bb7030af8a276f14691e46f7da0e9e))

### Docling libraries included in this release:
- docling 2.58.0
- docling-core 2.49.0
- docling-ibm-models 3.10.1
- docling-jobkit 1.7.0
- docling-mcp 1.3.2
- docling-parse 4.7.0
- docling-serve 1.7.1

## [v1.7.0](https://github.com/docling-project/docling-serve/releases/tag/v1.7.0) - 2025-10-17

### Feature

* **UI:** Add auto and orcmac options in demo UI ([#408](https://github.com/docling-project/docling-serve/issues/408)) ([`f5af71e`](https://github.com/docling-project/docling-serve/commit/f5af71e8f6de00d7dd702471a3eea2e94d882410))
* Docling with auto-ocr ([#403](https://github.com/docling-project/docling-serve/issues/403)) ([`d95ea94`](https://github.com/docling-project/docling-serve/commit/d95ea940870af0d8df689061baa50f6026efce28))

### Fix

* Run docling ui behind a reverse proxy using a context path ([#396](https://github.com/docling-project/docling-serve/issues/396)) ([`5344505`](https://github.com/docling-project/docling-serve/commit/53445057184aa731ee7456b33b70bc0ecf82f2a6))

### Docling libraries included in this release:
- docling 2.57.0
- docling-core 2.48.4
- docling-ibm-models 3.9.1
- docling-jobkit 1.6.0
- docling-mcp 1.3.2
- docling-parse 4.5.0
- docling-serve 1.7.0

## [v1.6.0](https://github.com/docling-project/docling-serve/releases/tag/v1.6.0) - 2025-10-03

### Feature

* Pin new version of jobkit with granite-docling and connectors ([#391](https://github.com/docling-project/docling-serve/issues/391)) ([`0595d31`](https://github.com/docling-project/docling-serve/commit/0595d31d5b357553426215ca6771796a47e41324))

### Fix

* Update locked dependencies ([#392](https://github.com/docling-project/docling-serve/issues/392)) ([`45f0f3c`](https://github.com/docling-project/docling-serve/commit/45f0f3c8f95d418ac30e3744d27d02a63f9e4490))
* **UI:** Allow both lowercase and uppercase extensions ([#386](https://github.com/docling-project/docling-serve/issues/386)) ([`8b22a39`](https://github.com/docling-project/docling-serve/commit/8b22a391418d22c1a4d706f880341f28702057b5))
* Correctly raise HTTPException for Gateway Timeout ([#382](https://github.com/docling-project/docling-serve/issues/382)) ([`d4eac05`](https://github.com/docling-project/docling-serve/commit/d4eac053f9ce0a60f9070127335bdd56e193d7fa))
* Pinning of higher version of dependencies to fix potential security issues ([#363](https://github.com/docling-project/docling-serve/issues/363)) ([`ba61af2`](https://github.com/docling-project/docling-serve/commit/ba61af23591eff200481aa2e532cf7d0701f0ea4))

### Documentation

* Fix docs for websocket breaking condition ([#390](https://github.com/docling-project/docling-serve/issues/390)) ([`f6b5f0e`](https://github.com/docling-project/docling-serve/commit/f6b5f0e06354d2db7d03d274b114499e3407dccf))

### Docling libraries included in this release:
- docling 2.55.1
- docling-core 2.48.4
- docling-ibm-models 3.9.1
- docling-jobkit 1.6.0
- docling-mcp 1.3.2
- docling-parse 4.5.0
- docling-serve 1.6.0

## [v1.5.1](https://github.com/docling-project/docling-serve/releases/tag/v1.5.1) - 2025-09-17

### Fix

* Remove old dependencies, fixes in docling-parse and more minor dependencies upgrade ([#362](https://github.com/docling-project/docling-serve/issues/362)) ([`513ae0c`](https://github.com/docling-project/docling-serve/commit/513ae0c119b66d3b17cf9a5d371a0f7971f43be7))
* Updates rapidocr deps ([#361](https://github.com/docling-project/docling-serve/issues/361)) ([`bde0406`](https://github.com/docling-project/docling-serve/commit/bde040661fb65c67699326cd6281c0e6232e26f2))

### Docling libraries included in this release:
- docling 2.52.0
- docling-core 2.48.1
- docling-ibm-models 3.9.1
- docling-jobkit 1.5.0
- docling-mcp 1.2.0
- docling-parse 4.5.0
- docling-serve 1.5.1

## [v1.5.0](https://github.com/docling-project/docling-serve/releases/tag/v1.5.0) - 2025-09-09

### Feature

* Add chunking endpoints ([#353](https://github.com/docling-project/docling-serve/issues/353)) ([`9d6def0`](https://github.com/docling-project/docling-serve/commit/9d6def0ec8b1804ad31aa71defa17658d73d29a1))

### Docling libraries included in this release:
- docling 2.46.0
- docling 2.51.0
- docling-core 2.47.0
- docling-ibm-models 3.9.1
- docling-jobkit 1.5.0
- docling-mcp 1.2.0
- docling-parse 4.4.0
- docling-serve 1.5.0

## [v1.4.1](https://github.com/docling-project/docling-serve/releases/tag/v1.4.1) - 2025-09-08

### Fix

* Trigger fix after ci fixes ([#355](https://github.com/docling-project/docling-serve/issues/355)) ([`b0360d7`](https://github.com/docling-project/docling-serve/commit/b0360d723bff202dcf44a25a3173ec1995945fc2))

### Docling libraries included in this release:
- docling 2.46.0
- docling 2.51.0
- docling-core 2.47.0
- docling-ibm-models 3.9.1
- docling-jobkit 1.4.1
- docling-mcp 1.2.0
- docling-parse 4.4.0
- docling-serve 1.4.1

## [v1.4.0](https://github.com/docling-project/docling-serve/releases/tag/v1.4.0) - 2025-09-05

### Feature

* **docling:** Perfomance improvements in parsing, new layout model, fixes in html processing ([#352](https://github.com/docling-project/docling-serve/issues/352)) ([`d64a2a9`](https://github.com/docling-project/docling-serve/commit/d64a2a974a276c7ae3b105c448fd79f77a653d20))

### Fix

* Upgrade to latest docling version with fixes ([#335](https://github.com/docling-project/docling-serve/issues/335)) ([`e544947`](https://github.com/docling-project/docling-serve/commit/e5449472b2a3e71796f41c8a58c251d8229305c1))

### Documentation

* Add split processing example ([#303](https://github.com/docling-project/docling-serve/issues/303)) ([`0d4545a`](https://github.com/docling-project/docling-serve/commit/0d4545a65a5a941fc1fdefda57e39cfb1ea106ab))
* Document DOCLING_NUM_THREADS environment variable ([#341](https://github.com/docling-project/docling-serve/issues/341)) ([`27fdd7b`](https://github.com/docling-project/docling-serve/commit/27fdd7b85ab18b3eece428366f46dc5cf0995e38))
* Fix parameters typo ([#333](https://github.com/docling-project/docling-serve/issues/333)) ([`81f0a8d`](https://github.com/docling-project/docling-serve/commit/81f0a8ddf80a532042d550ae4568f891458b45e7))
* Describe how to use Docling MCP ([#332](https://github.com/docling-project/docling-serve/issues/332)) ([`a69cc86`](https://github.com/docling-project/docling-serve/commit/a69cc867f5a3fb76648803ca866d65cc3a75c6b8))

### Docling libraries included in this release:
- docling 2.46.0
- docling 2.51.0
- docling-core 2.47.0
- docling-ibm-models 3.9.1
- docling-jobkit 1.4.1
- docling-mcp 1.2.0
- docling-parse 4.4.0
- docling-serve 1.4.0

## [v1.3.1](https://github.com/docling-project/docling-serve/releases/tag/v1.3.1) - 2025-08-21

### Fix

* Configuration and performance fixes via upgrade of packages ([#328](https://github.com/docling-project/docling-serve/issues/328)) ([`f02dbc0`](https://github.com/docling-project/docling-serve/commit/f02dbc01449fe1caf3fb4a73c0a5f4adf8265faf))

### Documentation

* Fix parameter in api key docs ([#323](https://github.com/docling-project/docling-serve/issues/323)) ([`37fe022`](https://github.com/docling-project/docling-serve/commit/37fe02277b3e2358eced28e15b4360e7c82d3b43))

## [v1.3.0](https://github.com/docling-project/docling-serve/releases/tag/v1.3.0) - 2025-08-14

### Feature

* Add configuration option for apikey security ([#322](https://github.com/docling-project/docling-serve/issues/322)) ([`9a64410`](https://github.com/docling-project/docling-serve/commit/9a644105523d312431993ded8dd88e064550a5db))
* Add RQ engine ([#315](https://github.com/docling-project/docling-serve/issues/315)) ([`885f319`](https://github.com/docling-project/docling-serve/commit/885f319d3a3488a4090869560447437a4104f14e))

### Documentation

* Example of docling-serve deployment in the RQ engine mode ([#321](https://github.com/docling-project/docling-serve/issues/321)) ([`71edf41`](https://github.com/docling-project/docling-serve/commit/71edf4184960d8664ef9da20617e2d0f91793d36))
* Handling models in docling-serve ([#319](https://github.com/docling-project/docling-serve/issues/319)) ([`6e9aa8c`](https://github.com/docling-project/docling-serve/commit/6e9aa8c759220458281c7fe4c87443ac41023eee))
* Add Gradio cache usage ([#312](https://github.com/docling-project/docling-serve/issues/312)) ([`d584895`](https://github.com/docling-project/docling-serve/commit/d584895e1108d71a0f45deadcd3c669eb0a58133))

## [v1.2.2](https://github.com/docling-project/docling-serve/releases/tag/v1.2.2) - 2025-08-13

### Fix

* Update of transformers module to 4.55.1 ([#316](https://github.com/docling-project/docling-serve/issues/316)) ([`7692eb2`](https://github.com/docling-project/docling-serve/commit/7692eb26006fd4deaa021180c99e23a1b65de506))

## [v1.2.1](https://github.com/docling-project/docling-serve/releases/tag/v1.2.1) - 2025-08-13

### Fix

* Handling of vlm model options and update deps ([#314](https://github.com/docling-project/docling-serve/issues/314)) ([`8b470cb`](https://github.com/docling-project/docling-serve/commit/8b470cba8ef500c271eb84c8368c8a1a1a5a6d6a))
* Add missing response type in sync endpoints ([#309](https://github.com/docling-project/docling-serve/issues/309)) ([`8048f45`](https://github.com/docling-project/docling-serve/commit/8048f4589a91de2b2b391ab33a326efd1b29f25b))

### Documentation

* Update readme to use v1 ([#306](https://github.com/docling-project/docling-serve/issues/306)) ([`b3058e9`](https://github.com/docling-project/docling-serve/commit/b3058e91e0c56e27110eb50f22cbdd89640bf398))
* Update deployment examples to use v1 API ([#308](https://github.com/docling-project/docling-serve/issues/308)) ([`63da9ee`](https://github.com/docling-project/docling-serve/commit/63da9eedebae3ad31d04e65635e573194e413793))
* Fix typo in v1 migration instructions ([#307](https://github.com/docling-project/docling-serve/issues/307)) ([`b15dc25`](https://github.com/docling-project/docling-serve/commit/b15dc2529f78d68a475e5221c37408c3f77d8588))

## [v1.2.0](https://github.com/docling-project/docling-serve/releases/tag/v1.2.0) - 2025-08-07

### Feature

* Workers without shared models and convert params ([#304](https://github.com/docling-project/docling-serve/issues/304)) ([`db3fdb5`](https://github.com/docling-project/docling-serve/commit/db3fdb5bc1a0ae250afd420d737abc4071a7546c))
* Add rocm image build support and fix cuda ([#292](https://github.com/docling-project/docling-serve/issues/292)) ([`fd1b987`](https://github.com/docling-project/docling-serve/commit/fd1b987e8dc174f1a6013c003dde33e9acbae39a))

## [v1.1.0](https://github.com/docling-project/docling-serve/releases/tag/v1.1.0) - 2025-07-30

### Feature

* Add docling-mcp in the distribution ([#290](https://github.com/docling-project/docling-serve/issues/290)) ([`ecb1874`](https://github.com/docling-project/docling-serve/commit/ecb1874a507bef83d102e0e031e49fed34298637))
* Add 3.0 openapi endpoint ([#287](https://github.com/docling-project/docling-serve/issues/287)) ([`ec594d8`](https://github.com/docling-project/docling-serve/commit/ec594d84fe36df23e7d010a2fcf769856c43600b))
* Add new source and target ([#270](https://github.com/docling-project/docling-serve/issues/270)) ([`3771c1b`](https://github.com/docling-project/docling-serve/commit/3771c1b55403bd51966d07d8f760d5c4fbcc1760))

### Fix

* Referenced paths relative to zip root ([#289](https://github.com/docling-project/docling-serve/issues/289)) ([`1333f71`](https://github.com/docling-project/docling-serve/commit/1333f71c9c6495342b2169d574e921f828446f15))

## [v1.0.1](https://github.com/docling-project/docling-serve/releases/tag/v1.0.1) - 2025-07-21

### Fix

* Docling update v2.42.0 ([#277](https://github.com/docling-project/docling-serve/issues/277)) ([`8706706`](https://github.com/docling-project/docling-serve/commit/8706706e8797b0a06ec4baa7cf87988311be68b6))

### Documentation

* Typo in README ([#276](https://github.com/docling-project/docling-serve/issues/276)) ([`766adb2`](https://github.com/docling-project/docling-serve/commit/766adb248113c7bd5144d14b3c82929a2ad29f8e))

## [v1.0.0](https://github.com/docling-project/docling-serve/releases/tag/v1.0.0) - 2025-07-14

### Feature

* V1 api with list of sources and target ([#249](https://github.com/docling-project/docling-serve/issues/249)) ([`56e328b`](https://github.com/docling-project/docling-serve/commit/56e328baf76b4bb0476fc6ca820b52034e4f97bf))
* Use orchestrators from jobkit ([#248](https://github.com/docling-project/docling-serve/issues/248)) ([`daa924a`](https://github.com/docling-project/docling-serve/commit/daa924a77e56d063ef17347dfd8a838872a70529))

### Breaking

* v1 api with list of sources and target ([#249](https://github.com/docling-project/docling-serve/issues/249)) ([`56e328b`](https://github.com/docling-project/docling-serve/commit/56e328baf76b4bb0476fc6ca820b52034e4f97bf))
* use orchestrators from jobkit ([#248](https://github.com/docling-project/docling-serve/issues/248)) ([`daa924a`](https://github.com/docling-project/docling-serve/commit/daa924a77e56d063ef17347dfd8a838872a70529))

## [v0.16.1](https://github.com/docling-project/docling-serve/releases/tag/v0.16.1) - 2025-07-07

### Fix

* Upgrade deps including, docling v2.40.0 with locks in models init ([#264](https://github.com/docling-project/docling-serve/issues/264)) ([`bfde1a0`](https://github.com/docling-project/docling-serve/commit/bfde1a0991c2da53b72c4f131ff74fa10f6340de))
* Missing tesseract osd ([#263](https://github.com/docling-project/docling-serve/issues/263)) ([`eb3892e`](https://github.com/docling-project/docling-serve/commit/eb3892ee141eb2c941d580b095d8a266f2d2610c))
* Properly load models at boot ([#244](https://github.com/docling-project/docling-serve/issues/244)) ([`149a8cb`](https://github.com/docling-project/docling-serve/commit/149a8cb1c0a16c1e0b7d17f40b88b4d6e8f0109d))

### Documentation

* Fix typo ([#259](https://github.com/docling-project/docling-serve/issues/259)) ([`93b8471`](https://github.com/docling-project/docling-serve/commit/93b84712b2c6d180908a197847b52b217a7ff05f))
* Change the doc example ([#258](https://github.com/docling-project/docling-serve/issues/258)) ([`c45b937`](https://github.com/docling-project/docling-serve/commit/c45b93706466a073ab4a5c75aa8a267110873e26))
* Update typo ([#247](https://github.com/docling-project/docling-serve/issues/247)) ([`50e431f`](https://github.com/docling-project/docling-serve/commit/50e431f30fbffa33f43727417fe746d20cbb9d6b))

## [v0.16.0](https://github.com/docling-project/docling-serve/releases/tag/v0.16.0) - 2025-06-25

### Feature

* Package updates and more cuda images ([#229](https://github.com/docling-project/docling-serve/issues/229)) ([`30aca92`](https://github.com/docling-project/docling-serve/commit/30aca92298ab0d86bb4debcfcacb2dd8b9040a27))

### Documentation

* Update example resources and improve README ([#231](https://github.com/docling-project/docling-serve/issues/231)) ([`80755a7`](https://github.com/docling-project/docling-serve/commit/80755a7d5955f7d0c53df8e558fdd852dd1f5b75))

## [v0.15.0](https://github.com/docling-project/docling-serve/releases/tag/v0.15.0) - 2025-06-17

### Feature

* Use redocs and scalar as api docs ([#228](https://github.com/docling-project/docling-serve/issues/228)) ([`873d05a`](https://github.com/docling-project/docling-serve/commit/873d05aefe141c63b9c1cf53b23b4fa8c96de05d))

### Fix

* "tesserocr" instead of "tesseract_cli" in usage docs ([#223](https://github.com/docling-project/docling-serve/issues/223)) ([`196c5ce`](https://github.com/docling-project/docling-serve/commit/196c5ce42a04d77234a4212c3d9b9772d2c2073e))

## [v0.14.0](https://github.com/docling-project/docling-serve/releases/tag/v0.14.0) - 2025-06-17

### Feature

* Read supported file extensions from docling ([#214](https://github.com/docling-project/docling-serve/issues/214)) ([`524f6a8`](https://github.com/docling-project/docling-serve/commit/524f6a8997b86d2f869ca491ec8fb40585b42ca4))

### Fix

* Typo in Headline ([#220](https://github.com/docling-project/docling-serve/issues/220)) ([`d5455b7`](https://github.com/docling-project/docling-serve/commit/d5455b7f66de39ea1f8b8927b5968d2baa23ca88))

## [v0.13.0](https://github.com/docling-project/docling-serve/releases/tag/v0.13.0) - 2025-06-04

### Feature

* Upgrade docling to 2.36 ([#212](https://github.com/docling-project/docling-serve/issues/212)) ([`ffea347`](https://github.com/docling-project/docling-serve/commit/ffea34732b24fdd438fabd6df02d3d9ce66b4534))

## [v0.12.0](https://github.com/docling-project/docling-serve/releases/tag/v0.12.0) - 2025-06-03

### Feature

* Export annotations in markdown and html (Docling upgrade) ([#202](https://github.com/docling-project/docling-serve/issues/202)) ([`c4c41f1`](https://github.com/docling-project/docling-serve/commit/c4c41f16dff83c5d2a0b8a4c625b5de19b36b7c5))

### Fix

* Processing complex params in multipart-form ([#210](https://github.com/docling-project/docling-serve/issues/210)) ([`7066f35`](https://github.com/docling-project/docling-serve/commit/7066f3520a88c07df1c80a0cc6c4339eaac4d6a7))

### Documentation

* Add openshift replicasets examples ([#209](https://github.com/docling-project/docling-serve/issues/209)) ([`6a8190c`](https://github.com/docling-project/docling-serve/commit/6a8190c315792bd1e0e2b0af310656baaa5551e5))

## [v0.11.0](https://github.com/docling-project/docling-serve/releases/tag/v0.11.0) - 2025-05-23

### Feature

* Page break placeholder in markdown exports options ([#194](https://github.com/docling-project/docling-serve/issues/194)) ([`32b8a80`](https://github.com/docling-project/docling-serve/commit/32b8a809f348bf9fbde657f93589a56935d3749d))
* Clear results registry ([#192](https://github.com/docling-project/docling-serve/issues/192)) ([`de002df`](https://github.com/docling-project/docling-serve/commit/de002dfcdc111c942a08b156c84b7fa22b3fbaf3))
* Upgrade to Docling 2.33.0 ([#198](https://github.com/docling-project/docling-serve/issues/198)) ([`abe5aa0`](https://github.com/docling-project/docling-serve/commit/abe5aa03f54d44ecf5c6d76e3258028997a53e68))
* Api to trigger offloading the models ([#188](https://github.com/docling-project/docling-serve/issues/188)) ([`00be428`](https://github.com/docling-project/docling-serve/commit/00be4284904d55b78c75c5475578ef11c2ade94c))
* Figure annotations @ docling components 0.0.7 ([#181](https://github.com/docling-project/docling-serve/issues/181)) ([`3ff1b2f`](https://github.com/docling-project/docling-serve/commit/3ff1b2f9834aca37472a895a0e3da47560457d77))

### Fix

* Usage of hashlib for FIPS ([#171](https://github.com/docling-project/docling-serve/issues/171)) ([`8406fb9`](https://github.com/docling-project/docling-serve/commit/8406fb9b59d83247b8379974cabed497703dfc4d))

### Documentation

* Example and instructions on how to load model weights to persistent volume ([#197](https://github.com/docling-project/docling-serve/issues/197)) ([`3f090b7`](https://github.com/docling-project/docling-serve/commit/3f090b7d15eaf696611d89bbbba5b98569610828))
* Async api usage and fixes ([#195](https://github.com/docling-project/docling-serve/issues/195)) ([`21c1791`](https://github.com/docling-project/docling-serve/commit/21c1791e427f5b1946ed46c68dfda03c957dca8f))

## [v0.10.1](https://github.com/docling-project/docling-serve/releases/tag/v0.10.1) - 2025-04-30

### Fix

* Avoid missing specialized keys in the options hash ([#166](https://github.com/docling-project/docling-serve/issues/166)) ([`36787bc`](https://github.com/docling-project/docling-serve/commit/36787bc0616356a6199da618d8646de51636b34e))
* Allow users to set the area threshold for picture descriptions ([#165](https://github.com/docling-project/docling-serve/issues/165)) ([`509f488`](https://github.com/docling-project/docling-serve/commit/509f4889f8ed4c0f0ce25bec4126ef1f1199797c))
* Expose max wait time in sync endpoints ([#164](https://github.com/docling-project/docling-serve/issues/164)) ([`919cf5c`](https://github.com/docling-project/docling-serve/commit/919cf5c0414f2f11eb8012f451fed7a8f582b7ad))
* Add flash-attn for cuda images ([#161](https://github.com/docling-project/docling-serve/issues/161)) ([`35c2630`](https://github.com/docling-project/docling-serve/commit/35c2630c613cf229393fc67b6938152b063ff498))

## [v0.10.0](https://github.com/docling-project/docling-serve/releases/tag/v0.10.0) - 2025-04-28

### Feature

* Add support for file upload and return as file in async endpoints ([#152](https://github.com/docling-project/docling-serve/issues/152)) ([`c65f3c6`](https://github.com/docling-project/docling-serve/commit/c65f3c654c76c6b64b6aada1f0a153d74789d629))

### Documentation

* Fix new default pdf_backend ([#158](https://github.com/docling-project/docling-serve/issues/158)) ([`829effe`](https://github.com/docling-project/docling-serve/commit/829effec1a1b80320ccaf2c501be8015169b6fa3))
* Fixing small typo in docs ([#155](https://github.com/docling-project/docling-serve/issues/155)) ([`14bafb2`](https://github.com/docling-project/docling-serve/commit/14bafb26286b94f80b56846c50d6e9a6d99a9763))

## [v0.9.0](https://github.com/docling-project/docling-serve/releases/tag/v0.9.0) - 2025-04-25

### Feature

* Expose picture description options ([#148](https://github.com/docling-project/docling-serve/issues/148)) ([`4c9571a`](https://github.com/docling-project/docling-serve/commit/4c9571a052d5ec0044e49225bc5615e13cdb0a56))
* Add parameters for Kubeflow pipeline engine (WIP) ([#107](https://github.com/docling-project/docling-serve/issues/107)) ([`26bef5b`](https://github.com/docling-project/docling-serve/commit/26bef5bec060f0afd8d358816b68c3f2c0dd4bc2))

### Fix

* Produce image artifacts in referenced mode ([#151](https://github.com/docling-project/docling-serve/issues/151)) ([`71c5fae`](https://github.com/docling-project/docling-serve/commit/71c5fae505366459fd481d2ecdabc5ebed94d49c))

### Documentation

* Vlm and picture description options ([#149](https://github.com/docling-project/docling-serve/issues/149)) ([`91956cb`](https://github.com/docling-project/docling-serve/commit/91956cbf4e91cf82bb4d54ace397cdbbfaf594ba))

## [v0.8.0](https://github.com/docling-project/docling-serve/releases/tag/v0.8.0) - 2025-04-22

### Feature

* Add option for vlm pipeline ([#143](https://github.com/docling-project/docling-serve/issues/143)) ([`ee89ee4`](https://github.com/docling-project/docling-serve/commit/ee89ee4daee5e916bd6a3bdb452f78934cd03f60))
* Expose more conversion options ([#142](https://github.com/docling-project/docling-serve/issues/142)) ([`6b3d281`](https://github.com/docling-project/docling-serve/commit/6b3d281f02905c195ab75f25bb39f5c4d4e7b680))
* **UI:** Change UI to use async endpoints ([#131](https://github.com/docling-project/docling-serve/issues/131)) ([`b598872`](https://github.com/docling-project/docling-serve/commit/b598872e5c48928ac44417a11bb7acc0e5c3f0c6))

### Fix

* **UI:** Use https when calling the api ([#139](https://github.com/docling-project/docling-serve/issues/139)) ([`57f9073`](https://github.com/docling-project/docling-serve/commit/57f9073bc0daf72428b068ea28e2bec7cd76c37b))
* Fix permissions in docker image ([#136](https://github.com/docling-project/docling-serve/issues/136)) ([`c1ce471`](https://github.com/docling-project/docling-serve/commit/c1ce4719c933179ba3c59d73d0584853bbd6fa6a))
* Picture caption visuals ([#129](https://github.com/docling-project/docling-serve/issues/129)) ([`5dfb75d`](https://github.com/docling-project/docling-serve/commit/5dfb75d3b9a7022d1daad12edbb8ec7bbf9aa264))

### Documentation

* Fix required permissions for oauth2-proxy requests ([#141](https://github.com/docling-project/docling-serve/issues/141)) ([`087417e`](https://github.com/docling-project/docling-serve/commit/087417e5c2387d4ed95500222058f34d8a8702aa))
* Update deployment examples ([#135](https://github.com/docling-project/docling-serve/issues/135)) ([`525a43f`](https://github.com/docling-project/docling-serve/commit/525a43ff6f04b7cc80f9dd6a0e653a8d8c4ab317))
* Fix image tag ([#124](https://github.com/docling-project/docling-serve/issues/124)) ([`420162e`](https://github.com/docling-project/docling-serve/commit/420162e674cc38b4c3c13673ffbee4c20a1b15f1))

## [v0.7.0](https://github.com/docling-project/docling-serve/releases/tag/v0.7.0) - 2025-03-31

### Feature

* Expose TLS settings and example deploy with oauth-proxy ([#112](https://github.com/docling-project/docling-serve/issues/112)) ([`7a0faba`](https://github.com/docling-project/docling-serve/commit/7a0fabae07020c2659dbb22c3b0359909051a74c))
* Offline static files ([#109](https://github.com/docling-project/docling-serve/issues/109)) ([`68772bb`](https://github.com/docling-project/docling-serve/commit/68772bb6f0a87b71094a08ff851f5754c6ca6163))
* Update to Docling 2.28 ([#106](https://github.com/docling-project/docling-serve/issues/106)) ([`20ec87a`](https://github.com/docling-project/docling-serve/commit/20ec87a63a99145bc0ad7931549af8a0c30db641))

### Fix

* Move ARGs to prevent cache invalidation ([#104](https://github.com/docling-project/docling-serve/issues/104)) ([`e30f458`](https://github.com/docling-project/docling-serve/commit/e30f458923d34c169db7d5a5c296848716e8cac4))

## [v0.6.0](https://github.com/docling-project/docling-serve/releases/tag/v0.6.0) - 2025-03-17

### Feature

* Expose options for new features ([#92](https://github.com/docling-project/docling-serve/issues/92)) ([`ec57b52`](https://github.com/docling-project/docling-serve/commit/ec57b528ed3f8e7b9604ff4cdf06da3d52c714dd))

### Fix

* Allow changes in CORS settings ([#100](https://github.com/docling-project/docling-serve/issues/100)) ([`422c402`](https://github.com/docling-project/docling-serve/commit/422c402bab7f05e46274ede11f234a19a62e093e))
* Avoid exploding options cache using lru and expose size parameter ([#101](https://github.com/docling-project/docling-serve/issues/101)) ([`ea09028`](https://github.com/docling-project/docling-serve/commit/ea090288d3eec4ea8fbdcd32a6a497a99c89189d))
* Increase timeout_keep_alive and allow parameter changes ([#98](https://github.com/docling-project/docling-serve/issues/98)) ([`07c48ed`](https://github.com/docling-project/docling-serve/commit/07c48edd5d9437219d9623e3d05bc5166c5bb85a))
* Add warning when using incompatible parameters ([#99](https://github.com/docling-project/docling-serve/issues/99)) ([`a212547`](https://github.com/docling-project/docling-serve/commit/a212547d28d6588c65e52000dc7bc04f3f77e69e))
* **ui:** Use --port parameter and avoid failing when image is not found ([#97](https://github.com/docling-project/docling-serve/issues/97)) ([`c76daac`](https://github.com/docling-project/docling-serve/commit/c76daac70c87da412f791666881e48b74688b060))

### Documentation

* Simplify README and move details to docs ([#102](https://github.com/docling-project/docling-serve/issues/102)) ([`fd8e40a`](https://github.com/docling-project/docling-serve/commit/fd8e40a00849771263d9b75b9a56f6caeccb8517))

## [v0.5.1](https://github.com/docling-project/docling-serve/releases/tag/v0.5.1) - 2025-03-10

### Fix

* Submodules in wheels ([#85](https://github.com/docling-project/docling-serve/issues/85)) ([`a92ad48`](https://github.com/docling-project/docling-serve/commit/a92ad48b287bfcb134011dc0fc3f91ee04e067ee))

## [v0.5.0](https://github.com/docling-project/docling-serve/releases/tag/v0.5.0) - 2025-03-07

### Feature

* Async api ([#60](https://github.com/docling-project/docling-serve/issues/60)) ([`82f8900`](https://github.com/docling-project/docling-serve/commit/82f890019745859699c1b01f9ccfb64cb7e37906))
* Display version in fastapi docs ([#78](https://github.com/docling-project/docling-serve/issues/78)) ([`ed851c9`](https://github.com/docling-project/docling-serve/commit/ed851c95fee5f59305ddc3dcd5c09efce618470b))

### Fix

* Remove uv from image, merge ARG and ENV declarations ([#57](https://github.com/docling-project/docling-serve/issues/57)) ([`c95db36`](https://github.com/docling-project/docling-serve/commit/c95db3643807a4dfb96d93c8e10d6eb486c49a30))
* **docs:** Remove comma in convert/source curl example ([#73](https://github.com/docling-project/docling-serve/issues/73)) ([`05df073`](https://github.com/docling-project/docling-serve/commit/05df0735d35a589bdc2a11fcdd764a10f700cb6f))

## [v0.4.0](https://github.com/docling-project/docling-serve/releases/tag/v0.4.0) - 2025-02-26

### Feature

* New container images ([#68](https://github.com/docling-project/docling-serve/issues/68)) ([`7e6d9cd`](https://github.com/docling-project/docling-serve/commit/7e6d9cdef398df70a5b4d626aeb523c428c10d56))
* Render DoclingDocument with npm docling-components in the example UI ([#65](https://github.com/docling-project/docling-serve/issues/65)) ([`c430d9b`](https://github.com/docling-project/docling-serve/commit/c430d9b1a162ab29104d86ebaa1ac5a5488b1f09))

## [v0.3.0](https://github.com/docling-project/docling-serve/releases/tag/v0.3.0) - 2025-02-19

### Feature

* Add new docling-serve cli ([#50](https://github.com/docling-project/docling-serve/issues/50)) ([`ec33a61`](https://github.com/docling-project/docling-serve/commit/ec33a61faa7846b9b7998fbf557ebe39a3b800f6))

### Fix

* Set DOCLING_SERVE_ARTIFACTS_PATH in images ([#53](https://github.com/docling-project/docling-serve/issues/53)) ([`4877248`](https://github.com/docling-project/docling-serve/commit/487724836896576ca4f98e84abf15fd1c383bec8))
* Set root UI path when behind proxy ([#38](https://github.com/docling-project/docling-serve/issues/38)) ([`c64a450`](https://github.com/docling-project/docling-serve/commit/c64a450bf9ba9947ab180e92bef2763ff710b210))
* Support python 3.13 and docling updates and switch to uv ([#48](https://github.com/docling-project/docling-serve/issues/48)) ([`ae3b490`](https://github.com/docling-project/docling-serve/commit/ae3b4906f1c0829b1331ea491f3518741cabff71))
