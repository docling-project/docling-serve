## Contributing In General

Our project welcomes external contributions. If you have an itch, please feel
free to scratch it.

To contribute code or documentation, please submit a [pull request](https://github.com/docling-project/docling-serve/pulls).

A good way to familiarize yourself with the codebase and contribution process is
to look for and tackle low-hanging fruit in the [issue tracker](https://github.com/docling-project/docling-serve/issues).
Before embarking on a more ambitious contribution, please quickly [get in touch](#communication) with us.

For general questions or support requests, please refer to the [discussion section](https://github.com/docling-project/docling-serve/discussions).

**Note: We appreciate your effort, and want to avoid a situation where a contribution
requires extensive rework (by you or by us), sits in backlog for a long time, or
cannot be accepted at all!**

### Proposing new features

If you would like to implement a new feature, please [raise an issue](https://github.com/docling-project/docling-serve/issues)
before sending a pull request so the feature can be discussed. This is to avoid
you wasting your valuable time working on a feature that the project developers
are not interested in accepting into the code base.

### Fixing bugs

If you would like to fix a bug, please [raise an issue](https://github.com/docling-project/docling-serve/issues) before sending a
pull request so it can be tracked.

### Merge approval

The project maintainers use LGTM (Looks Good To Me) in comments on the code
review to indicate acceptance. A change requires LGTMs from two of the
maintainers of each component affected.

For a list of the maintainers, see the [MAINTAINERS.md](MAINTAINERS.md) page.

### AI-assisted contributions

You can use AI coding agents to prepare a contribution. The guidance for agents is in
[AGENTS.md](AGENTS.md). The human who opens the pull request is responsible for it:

- Reproduce the problem on the current `main` before you change code.
- Search open and recently merged pull requests and issues for the same problem.
- In the pull request description, state the behavior before and after, the commands you
  ran with their results, and the checks you did not run.
- Read review comments yourself. Do not post AI-generated replies without reading them.

## Legal

Each source file must include a license header for the MIT
Software. Using the SPDX format is the simplest approach.
e.g.

```text
/*
Copyright IBM Inc. All rights reserved.

SPDX-License-Identifier: MIT
*/
```

We have tried to make it as easy as possible to make contributions. This
applies to how we handle the legal aspects of contribution. We use the
same approach - the [Developer's Certificate of Origin 1.1 (DCO)](https://github.com/hyperledger/fabric/blob/master/docs/source/DCO1.1.txt) - that the Linux® Kernel [community](https://elinux.org/Developer_Certificate_Of_Origin)
uses to manage code contributions.

We simply ask that when submitting a patch for review, the developer
must include a sign-off statement in the commit message.

Here is an example Signed-off-by line, which indicates that the
submitter accepts the DCO:

```text
Signed-off-by: John Doe <john.doe@example.com>
```

You can include this automatically when you commit a change to your
local git repository using the following command:

```text
git commit -s
```

## Communication

Please feel free to connect with us using the [discussion section](https://github.com/docling-project/docling-serve/discussions).

## Developing

### Usage of `uv`

We use [uv](https://docs.astral.sh/uv/) to manage dependencies.

#### Installation

To install `uv`, follow the documentation here: <https://docs.astral.sh/uv/getting-started/installation/>

#### Create a Virtual Environment and Install Dependencies

To create the virtual environment and install the dependencies, run:

```bash
uv sync --frozen --all-extras --no-extra flash-attn
```

To run a command in the environment, prefix it with `uv run`, for example `uv run pytest`.

#### (Advanced) Use a Specific Python Version

If you need to work with a specific Python version, run:

```bash
uv venv --python 3.11
```

#### Add a new dependency

```bash
uv add NAME
```

## Coding style guidelines

We use the following tools to enforce code style:

- [Ruff](https://docs.astral.sh/ruff/), as linter and code formatter
- [ty](https://docs.astral.sh/ty/), as static type checker

A set of styling checks is defined and managed through [prek](https://pypi.org/project/prek/), a fast runner for pre-commit-compatible hook configs.
To run those checks automatically before a commit is finalized, install the hooks in your local repository:

```bash
uv run prek install
```

To run the checks on-demand, run:

```shell
uv run prek run --all-files
```

The `Makefile` also provides shortcuts: `make check` runs the read-only Ruff, ty and lock checks, and `make fix` applies the Ruff formatter and auto-fixes.

Note: Checks like `Ruff` will "fail" if they modify files. This is because hook runners don't like to see files modified by their hooks. In these cases, `git add` the modified files and `git commit` again.

On pull requests, the Ruff linter and formatter run on the changed files right away, without waiting for a maintainer to approve the CI run. The full CI, including ty and the tests, runs after the approval.
