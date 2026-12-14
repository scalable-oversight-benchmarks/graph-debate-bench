# Build with Tectonic (self-contained; fetches packages on demand, caches them).
#   make          -> build main.pdf
#   make watch    -> rebuild on save
#   make clean    -> remove the PDF
#   make figs-small -> downsample the phone photos in place (already applied here)

TEX := main.tex
PDF := main.pdf   # copied to ../implicit-prior.pdf after a rebuild
FIGS := $(wildcard figs/*.png)

.PHONY: all watch clean figs-small

all: $(PDF)

$(PDF): $(TEX) $(FIGS)
	tectonic $(TEX)

watch:
	@echo "watching $(TEX) and figs/ (ctrl-C to stop)"
	@while true; do \
		$(MAKE) --no-print-directory all; \
		sleep 1; \
	done

clean:
	rm -f $(PDF)

figs-small:
	@mkdir -p figs/small
	@for f in $(FIGS); do \
		sips --resampleWidth 1600 "$$f" --out "figs/small/$$(basename $$f)" >/dev/null; \
	done
	@echo "wrote figs/small/ -- point \\graphicspath or \\includegraphics there to shrink the PDF"
