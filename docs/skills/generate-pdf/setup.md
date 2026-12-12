# Set up the Perl PDF builder

For the branch-local Rust builder candidate on `release/2.0.x`, see the
[Rust CLI guide](../../CLI.md). Building or running it through Cargo uses the
pinned Rust/Cargo 1.95.0 toolchain and `pdflatex`. Perl and Poppler are needed
for the frozen-pin comparison and PDF verification suite. A compiled
executable records compiler identity at build time and does not require Rust,
Cargo, or Git at runtime. The instructions below remain the setup for the
maintained Perl release builder.

Start with the [README quick start](../../../README.md#quick-start-for-david-on-macos)
for David's macOS route. These details help an LLM diagnose an existing machine
or prepare another supported environment.

## macOS

Install Homebrew using its official instructions and follow its displayed
shell setup steps. Install Git, Perl, and the full MacTeX distribution.
The Homebrew formula supplies Perl 5.44.0 as checked on 2026-12-08.
A full TeX installation supplies the legacy book's LaTeX packages and fonts.
Allow several gigabytes of disk space for MacTeX.

```sh
brew install git perl
brew install --cask mactex-no-gui
export PATH="$(brew --prefix perl)/bin:/Library/TeX/texbin:$PATH"
```

Reuse a working full MacTeX installation if one exists. The export applies to
the current Terminal session and works with Homebrew on Apple Silicon or
Intel. Run it in each new session, or let the user choose a persistent shell
configuration. The system `/usr/bin/perl` may be older; check the interpreter
actually selected.

```sh
command -v git
command -v perl
perl -e 'die "Expected Perl 5.44.0, got $^V\n" unless $^V eq v5.44.0; print "Perl $^V ready\n"'
command -v pdflatex
pdflatex --version
```

If Homebrew's Perl version has advanced, an exact-version installation can
be made with [perlbrew](https://perlbrew.pl/Installation.html). Once perlbrew is
installed and its shell setup is active, use the following commands.

```sh
perlbrew install perl-5.44.0
perlbrew use perl-5.44.0
perl -e 'print "$^V\n"'
```

This route compiles Perl and needs the platform's compiler toolchain. On macOS,
follow the Command Line Tools prompt or install them with `xcode-select --install`.
Keep the selected perlbrew interpreter ahead of Homebrew Perl for this session.

## Get the correct checkout

For a fresh checkout, run the following from a directory where you want to
keep the repository.

```sh
git clone --branch release/1.1.x --single-branch https://github.com/calyau/problemarium.git "$HOME/problemarium"
cd "$HOME/problemarium"
git branch --show-current
git rev-parse HEAD
git status --short
```

HTTPS cloning avoids requiring David to configure an SSH key. The maintained
`release/1.1.x` branch is available on GitHub.

If an existing checkout contains user edits, inspect its branch, HEAD, and
status before switching or updating. Obtain the requested source version while
preserving those edits. Record a supplied snapshot's origin when Git metadata
is absent. The source must contain `lib/Problemarium/Builder.pm` and the two
maintained root entrypoints.

## Linux

Use Git, Perl 5.44.0, and TeX Live with `pdflatex` on `PATH`. The build uses
only Perl core modules. On Debian or Ubuntu, the following installs Git and a
full TeX distribution. Installing `texlive-full` is large.

```sh
sudo apt-get update
sudo apt-get install git build-essential texlive-full
```

Use an existing exact-version Perl or install 5.44.0 through perlbrew as above.
Other distributions should use their corresponding Git, compiler, and TeX Live
packages. Confirm the interpreter and TeX paths before using the generation
commands in [SKILL.md](SKILL.md). On a case-sensitive filesystem, setting
`export texmf_casefold_search=0` exercises exact-case TeX lookup.

## Dependency check

The builder loads core Perl modules, including `JSON::PP`, `Digest::SHA`,
`Encode`, `File::Temp`, and `Getopt::Long`. No CPAN installation is required
for a complete Perl 5.44.0 installation. PDF generation requires neither Octave
nor MATLAB. Python and Poppler are optional verification tools.

Check the book's LaTeX package availability before attempting a long build.

```sh
for package in geometry graphicx amssymb verbatim float amsmath hyperref; do
  kpsewhich "$package.sty" || break
done
```

If any lookup fails, install the missing TeX package through the selected TeX
distribution. A full MacTeX or TeX Live installation is the simplest setup.

The existing Perl regression suite is optional for ordinary regeneration.
For a tooling change, run it from the repository root with `prove` from the
selected Perl installation. The rendered fixtures also require Poppler's
`pdftotext` (`brew install poppler` on macOS).

```sh
perl "$(command -v prove)" t/build.t t/book.t t/replace.t
```

Official installation references are [Homebrew](https://brew.sh/),
[Homebrew Perl](https://formulae.brew.sh/formula/perl),
[MacTeX without GUI apps](https://formulae.brew.sh/cask/mactex-no-gui), and
[Perl downloads](https://www.perl.org/get.html).
