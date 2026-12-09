# Third-party notices

This repository's own content is licensed under the Apache License 2.0
(`LICENSE`, `NOTICE`). It holds no third-party source code.

The **container image** this repository's CI builds and publishes,
`ghcr.io/urmanac/chudmax/web`, is a different matter: it is built from another
project's source (`web-image/Dockerfile` copies Strata's `terminal/` directory
into a `python:3.12-slim` base and installs Strata's runtime Python packages).
Publishing that image redistributes the works below. The published Helm chart
contains none of them.

This is an inventory of what was found in Strata's tree at the pin, not a
complete list and not legal advice. Strata's `terminal/` directory is large,
and several of its files come from other projects or from models without a
license notice beside them; those are named under "Model-derived files" and
"Left out of the image" with what is and is not known. Each entry says where
the work or its notice sits inside the image.

It describes the image from version 0.1.1 on. The 0.1.0 image was built
before `/app/LICENSE` was added and before the directory under "Left out of
the image" was removed.

## Strata

- Source: <https://github.com/kingdonb/Strata> (a fork of
  <https://github.com/Niko1221/Strata>), the `terminal/` directory at the commit
  pinned in `web-image/README.md`, without
  `data/experimental-speed-projection/` (see "Left out of the image").
- License: MIT.
- In the image: `/app/LICENSE` (copied from the Strata checkout by
  `web-image/Dockerfile`).

```
MIT License

Copyright (c) 2026 Niko1221 and the Strata contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## KaTeX 0.19.0

- Source: <https://katex.org>, the npm package `katex` 0.19.0, vendored by
  Strata under `terminal/serve/web/vendor/katex/` (Strata's `PROVENANCE.json`
  beside it records the version, the checksums and the one change Strata made
  to `katex.min.css`).
- License: MIT.
- In the image: `/app/terminal/serve/web/vendor/katex/LICENSE`.

```
The MIT License (MIT)

Copyright (c) 2013-2020 Khan Academy and other contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Outfit fonts

- Source: <https://github.com/Outfitio/Outfit-Fonts>, two `woff2` files under
  Strata's `terminal/serve/web/fonts/`.
- License: SIL Open Font License 1.1.
- Copyright 2021 The Outfit Project Authors.
- In the image: `/app/terminal/serve/web/fonts/OFL.txt` (the full license text).

## Attributions carried in Strata's source

Strata's `terminal/` directory names these in its own files. They are listed
here so a reader of the image can find them; the wording in Strata's files is
the authoritative one.

| Work | License and copyright, as Strata states it | Where in the image |
|---|---|---|
| sFNX (<https://github.com/johnfink8/sfnx>), one adapted test | MIT, Copyright (c) 2026 John Fink | `/app/terminal/serve/test_parallel_yield.py` |
| llama.cpp, a ported image resize routine (source file only, not compiled into this image) | MIT, Copyright (c) 2023-2026 The ggml authors | `/app/terminal/tools/vision/own/image_prep.cpp` |
| llama.cpp (the agentionai fork), a dequantiser that Strata's file says is verbatim from the fork's `ggml/src/ggml-common.h` and `ggml/src/ggml-quants.c`, and a codebook table extracted from the same header (source and test data only, not compiled into this image) | The files carry no license or copyright line. llama.cpp is MIT, Copyright (c) 2023-2026 The ggml authors, as Strata states it in `image_prep.cpp`; whether the fork adds copyright holders was not checked. The MIT notice is reproduced below. | `/app/terminal/ref/tqp/` and `/app/terminal/tests/data/tqp/tq2t_lut_f16.hex` |
| Pillow, the routine llama.cpp's resize was adapted from | HPND | same file |
| quantscope (<https://github.com/1872183316/quantscope>) | MIT OR Apache-2.0 | `/app/terminal/tools/quantscope.py` |
| DFlash2 draft model notice (Inco AI). Only the license text and notice are in the image; the model weights are not. | Apache-2.0 | `/app/terminal/data/dflash2-tuned/LICENSE`, `NOTICE.md` |
| UnbiasedStrata (`robertkarl/UnbiasedStrata`), credited for a parser behaviour and a thinking-level convention | MIT; Strata's files give no copyright line | `/app/terminal/serve/test_inkling_thinking_default.py`, `/app/terminal/serve/inkling_dialect.py` |
| strata-nvfp4 (`sergqwer/strata-nvfp4`), credited as the source an engine path was ported from | MIT; Strata's file gives no copyright line | `/app/terminal/setup.py` |
| Strata, the agentionai fork (`agentionai/Strata`), credited as a port source | MIT; Strata's file gives no copyright line | `/app/terminal/setup.py` |
| stable-diffusion.cpp, named by Strata's noise generator, which Strata's file describes as its own code written to match that project's output | MIT, as Strata's files refer to the project; no code from it was identified in the image | `/app/terminal/tools/image/sdcpp_noise/` |

The last four rows are credits found in comments. Whether each marks copied
code that needs the other project's notice, or only an acknowledgement, was
not determined.

llama.cpp's MIT notice, for the two llama.cpp rows above. Strata's `ref/tqp/`
files do not carry it. The copyright line is the one Strata's `image_prep.cpp`
states; it was not compared with llama.cpp's own `LICENSE` file here.

```
MIT License

Copyright (c) 2023-2026 The ggml authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Model-derived files

Strata's tree holds small files recorded or cut from models, used as test
fixtures and templates. They are in the image because the whole `terminal/`
directory is copied. Strata's MIT license covers Strata's code; its own
documentation says the models' licenses apply to the models. Which license
each of these files carries was not verified, except where Strata states it.

| Files in the image | What they are | License |
|---|---|---|
| `/app/terminal/tools/qwen4_intake_fixtures/qwen3-0.6b.chat_template.jinja` | A chat template recorded from `unsloth/Qwen3-0.6B-GGUF` | Apache-2.0, as Strata's `serve/test_tool_format.py` states |
| `/app/terminal/serve/chat_template.jinja`, `/app/terminal/tests/data/hy4/chat_template.jinja`, `/app/terminal/tests/data/inkling/chat_template.jinja` | Chat templates of the models Strata serves | Not stated beside the files; not verified |
| `/app/terminal/tools/qwen4_intake_fixtures/*.json.gz`, `/app/terminal/tests/terminal/data/flash_next_iq3s_header.gguf` | Model file headers and metadata, no full weights | Not stated; not verified |
| `/app/terminal/tests/data/tqp/TQP*-blk.*.weight.bin` and `.f32` | Slices of model weight tensors used as decoder test vectors | Not stated; not verified |
| `/app/terminal/tools/image/gate/data/te_tok_merges.txt` | Tokenizer merge data | Not stated; not verified |

Other binary data under `/app/terminal/data/` (draft vocabularies, expert
profiles, fingerprints) was not traced to its origin.

## Left out of the image

`terminal/data/experimental-speed-projection/` in Strata's tree holds a control
vector (a `.gguf` file of about 480 KB, a `.json` and a README). Strata's
README there says it was made from a model's activations and that the model's
license, the Qwen Community License 1.0, applies to it. That license's terms
were not reviewed here. The mock engine this image runs does not load the
file, so `web-image/Dockerfile` removes the directory in its first build
stage and it is in no layer of the image from version 0.1.1 on. The 0.1.0
image includes it.

## Python packages installed into the image

`pip install -r terminal/requirements.txt` installs these from PyPI at the
versions Strata pins. pip installs each package's metadata, and the license file where the wheel
ships one, under
`/usr/local/lib/python3.12/site-packages/<package>-<version>.dist-info/`.

| Package | License (from the package's own metadata) |
|---|---|
| numpy | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| jinja2 | BSD-3-Clause |
| markupsafe | BSD-3-Clause |
| regex | Apache-2.0 AND CNRI-Python |
| pyyaml | MIT |
| tqdm | MPL-2.0 AND MIT |
| requests | Apache-2.0 |
| pillow | MIT-CMU |
| psutil | BSD-3-Clause |
| certifi | MPL-2.0 |
| truststore | MIT |
| charset-normalizer | MIT |
| idna | BSD-3-Clause |
| urllib3 | MIT |

## Base image

`python:3.12-slim` (the Docker Official Image): CPython under the Python
Software Foundation License, on Debian. Debian's packages carry their own
licenses, recorded in the image under `/usr/share/doc/*/copyright`.

## Not redistributed

The chart's `helm test` pod references a curl image by name; the cluster pulls
it at test time. Neither the chart nor this repository's CI copies or
republishes it.
