.DEFAULT_GOAL := help

# a failed generator must not leave a truncated .nc that looks up to date
.DELETE_ON_ERROR:

OPENSCAD ?= openscad
PART     := iphone-stand
PREVIEW  := preview
PLATES   ?= ../../../plates

# two design variants: half (default, outputs iphone-stand*) and round
# (outputs iphone-stand-round*), see README
STYLE    ?= half

# machine axis along the blank's length: y | x (then: make -B ... LONG_AXIS=x)
LONG_AXIS ?= y

CAM_ASM  := --imgsize=900,1000 --camera=-260,-130,190,25,0,50
CAM_RND  := --imgsize=900,1100 --camera=-300,-150,230,25,0,65
CAM_SIDE := --imgsize=800,700 --projection=o --camera=35,-300,55,35,0,55 --viewall
CAM_FLAT := --imgsize=1100,600 --camera=60,-150,200,80,0,0

SRC_GC   := $(PART)-gcode.py stand.py
SRC_EN   := $(PART)-engrave.py stand.py engrave.yaml

.PHONY: all half round wedge label fold-test fold-sander view view-wedge preview clean help

all: half round wedge ## build all outputs, both variants + saw wedge

half: $(PART).stl $(PART).nc $(PART)-engrave.nc ## build the half-seat variant (square top)

round: $(PART)-round.stl $(PART)-round.nc $(PART)-round-engrave.nc ## build the round variant (puck fully seated, round top)

wedge: miter-wedge.stl ## 3D-print STL: wedge blocks for the 55° mitre on the mitre saw

miter-wedge.stl: miter-wedge.scad
	$(OPENSCAD) --export-format binstl -o $@ $<

$(PART).stl: $(PART).scad
	$(OPENSCAD) --export-format binstl -o $@ -D 'view="assembled"' $<

$(PART)-round.stl: $(PART).scad
	$(OPENSCAD) --export-format binstl -o $@ -D 'view="assembled"' -D 'style="round"' $<

$(PART).nc: $(SRC_GC)
	python3 $< --long-axis $(LONG_AXIS) > $@

$(PART)-round.nc: $(SRC_GC)
	python3 $< --style round --long-axis $(LONG_AXIS) > $@

$(PART)-engrave.nc: $(SRC_EN)
	python3 $< --long-axis $(LONG_AXIS) --plates $(PLATES) > $@

$(PART)-round-engrave.nc: $(SRC_EN)
	python3 $< --style round --long-axis $(LONG_AXIS) --plates $(PLATES) > $@

label: label.pdf ## A6 sheet of labels: QR code to the source, OSHW logo

label.pdf: label.py oshw-logo.svg
	python3 $< $@

fold-test: fold-test.nc ## scrap test: groove for a folded joint, instead of the mitre saw

fold-test.nc: fold-test.py stand.py
	python3 $< > $@

fold-sander: fold-sander.stl ## 3D-print STL: sanding block for the slopes of the folded joint

fold-sander.stl: fold-sander.scad
	$(OPENSCAD) --export-format binstl -o $@ $<

VIEW ?= assembled

view-wedge: ## open the wedge blocks on the saw in OpenSCAD
	nohup $(OPENSCAD) -D 'view="saw"' miter-wedge.scad >/dev/null 2>&1 &

view: ## open the model in OpenSCAD (VIEW=assembled|exploded|flat|upright|base, STYLE=half|round)
	nohup $(OPENSCAD) -D 'view="$(VIEW)"' -D 'style="$(STYLE)"' -D show_puck=true $(PART).scad >/dev/null 2>&1 &

preview: $(PREVIEW)/assembled.png $(PREVIEW)/side.png $(PREVIEW)/flat.png $(PREVIEW)/round.png ## render preview PNGs

$(PREVIEW)/assembled.png: $(PART).scad
	@mkdir -p $(PREVIEW)
	$(OPENSCAD) $(CAM_ASM) -o $@ -D 'view="assembled"' -D show_puck=true $<

$(PREVIEW)/round.png: $(PART).scad
	@mkdir -p $(PREVIEW)
	$(OPENSCAD) $(CAM_RND) -o $@ -D 'view="assembled"' -D 'style="round"' -D show_puck=true $<

$(PREVIEW)/side.png: $(PART).scad
	@mkdir -p $(PREVIEW)
	$(OPENSCAD) $(CAM_SIDE) -o $@ -D 'view="assembled"' -D show_puck=true $<

$(PREVIEW)/flat.png: $(PART).scad
	@mkdir -p $(PREVIEW)
	$(OPENSCAD) $(CAM_FLAT) -o $@ -D 'view="flat"' $<

clean: ## remove generated outputs
	rm -f $(PART).stl $(PART).nc $(PART)-engrave.nc
	rm -f $(PART)-round.stl $(PART)-round.nc $(PART)-round-engrave.nc
	rm -f miter-wedge.stl label.pdf fold-test.nc fold-sander.stl
	rm -rf $(PREVIEW)

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-28s\033[0m %s\n", $$1, $$2}'
