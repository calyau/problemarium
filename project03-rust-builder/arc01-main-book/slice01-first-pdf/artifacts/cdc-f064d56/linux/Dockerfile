FROM rust:1.95.0-bookworm@sha256:8e45ae5b178fa788bbbd818b42a1f93a6e2c03e7144badd5e0a37087537177e1
LABEL org.problemarium.purpose="project03-arc01-local-verification"
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    perl python3 python3-pil python3-pypdf python3-fitz poppler-utils \
    texlive-latex-base texlive-latex-recommended texlive-latex-extra \
    texlive-fonts-recommended cm-super \
    && dpkg-query -W > /usr/local/share/problemarium-package-versions.tsv \
    && rm -rf /var/lib/apt/lists/*
ENV texmf_casefold_search=0
RUN rustc --version && cargo --version && perl -e 'print "$^V\n"' \
    && pdflatex --version && pdftotext -v \
    && for package in geometry graphicx amssymb verbatim float amsmath hyperref; do kpsewhich "$package.sty" || exit 1; done
WORKDIR /work
