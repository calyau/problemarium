# Set up the Perl PDF builder

For the branch-local Rust builder candidate on `release/2.0.x`, see the
[Rust CLI guide](../../CLI.md). Building or running it through Cargo uses the
pinned Rust/Cargo 1.95.0 toolchain; `pdflatex` and its adjacent `kpsewhich`
support readiness checks and rendered builds. Perl, Git, and Poppler are
comparison and verification tools for the frozen 408492d and current-main
full-corpus tests. A compiled executable records compiler identity at build
time and does not require Rust, Cargo, or Git at runtime. The instructions
below remain the setup for the maintained Perl release builder.

Start with the [README quick start](../../../README.md#quick-start-for-macos)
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
```

Reuse a working full MacTeX installation if one exists. Once the repository
is cloned, run its environment check from the checkout.

```sh
perl Archive.pl --check
```

The bootstrap finds the standard Apple Silicon and Intel Homebrew Perl
locations and MacTeX's `/Library/TeX/texbin`. It adds them as fallbacks to the
script's PATH and restarts under Homebrew Perl 5.44.0 when needed. This happens
on every invocation, including ordinary builds. The check reports the actual
interpreter and TeX paths, checks the required LaTeX packages, and validates
the selected source collection and templates without creating build files.

For a nonstandard installation, activate the selected Perl yourself and use
`--pdflatex /absolute/path/to/pdflatex`. Check mode expects `kpsewhich` in the
same directory as that executable.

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
keep the repository. Git creates a new `problemarium` directory there.

```sh
git clone --branch release/1.1.x --single-branch https://github.com/calyau/problemarium.git
cd problemarium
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
packages. Run `perl Archive.pl --check` before using the generation commands in
[SKILL.md](SKILL.md). The automatic Homebrew/MacTeX bootstrap is macOS-specific. On a case-sensitive filesystem, setting
`export texmf_casefold_search=0` exercises exact-case TeX lookup.

## Dependency check

The builder loads core Perl modules, including `JSON::PP`, `Digest::SHA`,
`Encode`, `File::Temp`, and `Getopt::Long`. No CPAN installation is required
for a complete Perl 5.44.0 installation. PDF generation requires neither Octave
nor MATLAB. Python and Poppler are optional verification tools.

The built-in `--check` verifies the book's LaTeX packages with `kpsewhich`.
If a lookup fails, it names the missing package. Install that package through
the selected TeX distribution and repeat the check. A full MacTeX or TeX Live
installation supplies the required packages.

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
