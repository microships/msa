# Build the portable reader and its machine-readable reference graph together.
.PHONY: dist
dist:
	mud dist
	cp msd/index.toml msd/dist/index.toml
