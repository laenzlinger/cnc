.DEFAULT_GOAL := help

OPENSCAD ?= openscad
PART     := iphone-stand
PREVIEW  := preview
PLATES   ?= ../../../plates

CAM_ASM  := --imgsize=900,1000 --camera=-260,-130,190,25,0,50
CAM_SIDE := --imgsize=800,700 --projection=o --camera=35,-300,55,35,0,55 --viewall
CAM_FLAT := --imgsize=1100,600 --camera=60,-150,200,80,0,0

all: $(PART).stl $(PART).nc $(PART)-engrave.nc ## build all outputs

.PHONY: all view preview clean help

$(PART).stl: $(PART).scad ## assembled stand mesh (OpenSCAD)
	$(OPENSCAD) --export-format binstl -o $@ -D 'view="assembled"' $<

$(PART).nc: $(PART)-gcode.py ## flat-board G-code (seat, cable slot, outline)
	python3 $< > $@

$(PART)-engrave.nc: $(PART)-engrave.py engrave.yaml ## V-carve text via plates (run first)
	python3 $< --plates $(PLATES) > $@

VIEW ?= assembled

view: ## open the model in the OpenSCAD GUI (VIEW=assembled|exploded|flat|upright|base)
	nohup $(OPENSCAD) -D 'view="$(VIEW)"' -D show_puck=true $(PART).scad >/dev/null 2>&1 &

preview: $(PREVIEW)/assembled.png $(PREVIEW)/side.png $(PREVIEW)/flat.png ## render preview PNGs

$(PREVIEW)/assembled.png: $(PART).scad
	@mkdir -p $(PREVIEW)
	$(OPENSCAD) $(CAM_ASM) -o $@ -D 'view="assembled"' -D show_puck=true $<

$(PREVIEW)/side.png: $(PART).scad
	@mkdir -p $(PREVIEW)
	$(OPENSCAD) $(CAM_SIDE) -o $@ -D 'view="assembled"' -D show_puck=true $<

$(PREVIEW)/flat.png: $(PART).scad
	@mkdir -p $(PREVIEW)
	$(OPENSCAD) $(CAM_FLAT) -o $@ -D 'view="flat"' $<

clean: ## remove generated outputs
	rm -f $(PART).stl $(PART).nc $(PART)-engrave.nc
	rm -rf $(PREVIEW)

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-28s\033[0m %s\n", $$1, $$2}'
