# Contributing to humanize

Thanks for helping! humanize is BinX's package for values as people write them: sizes, times, numbers, money and lists, in many languages, and read back.

## Reporting a problem or an idea

Questions and open-ended ideas go to the [discussions board](https://github.com/orgs/binx-lang/discussions), shared by every BinX repository. For a bug or a concrete change, use the issue forms: they ask for what's needed to act on it (the value and the language, what humanize answers, what you expected, `binx --version`). Search the issues first; it may already be there. A security problem (a crash or a hang on hostile input) goes to GitHub's private [Report a vulnerability](https://github.com/binx-packages/humanize/security/advisories/new) form, never a public issue.

## Pull requests

Every change comes with a test, and `./test.sh` passes: it runs the tests and requires every line of the package to run. Format with `binx fmt`, and say what changed in the README. A change that touches speed comes with `binx bench` numbers before and after.

### A wrong word

The words of a language are in `languages/`, one text file for each topic, and those of a region in the folder inside it (`languages/fr/fr_ca/times.txt`), with only what differs. Change the line, then:

```sh
binx run tools/language.bx check fr-CA
binx run tools/language.bx make
./test.sh
```

Most lines come from Unicode's CLDR, and `binx run tools/language.bx diff fr` shows where ours say something else. When you change one of CLDR's, say in the pull request why people write it in another way, and put a `#` line above it that says so. A mistake in CLDR itself is best [reported there](https://cldr.unicode.org/index/bug-reports) too.

### A new language

`tools/download.sh` once, then `binx run tools/language.bx new nl Dutch` makes the files (the name is the whole English one: its function comes from it), and the README's [A new language](README.md#a-new-language) goes through the rest. A language comes in when somebody who speaks it has read every line. Add it to `LOCALES` in `tools/compare/icu.mjs`, and write its expected values in the tests of each topic.

Never edit `made/`, nor the line `export made.speaking.{...}` of `humanize.bx`: `make` writes them. When a merge conflicts there, take either side (`git checkout --theirs made`) and run `make` again.

### The comparisons

`tools/compare/` has the programs that wrote `tests/data/`. Each says at its top how to run it, with more values and another seed for a longer list. When a difference is on purpose, it goes in the `is_known` of its test, with the reason.

For anything bigger than a fix, open an issue first. One pull request per change.

Everything else (how to behave, what makes a good change) is in the [BinX contributing guide](https://github.com/binx-lang/compiler/blob/main/CONTRIBUTING.md).

## License of contributions

This repository is licensed under the [Apache License, Version 2.0](LICENSE). By sending a pull request, you agree that your contribution is licensed the same way (section 5 of the license), including its patent grant. Only send code you wrote yourself, or code whose license allows it.
