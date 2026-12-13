#!/bin/bash
set -e
O=/workspace/unit1_cad_revB/pkg; PY=/workspace/unit1_cad/venv/bin/python; S=/workspace/unit1_cad_revB/scripts
cd /workspace/unit1_cad_revB
$PY $S/draw.py $O > logs/draw.log 2>&1
$PY $S/finalize.py $O >> logs/draw.log 2>&1
$PY $S/preview.py $O > logs/preview.log 2>&1
$PY $S/cover.py $O >> logs/draw.log 2>&1
pdfunite $O/cover.pdf $O/U1L_frame_parts_list_revB.pdf $(ls $O/drawings/*.pdf | sort) $O/unit1_6ftL_frame_drawings_revB.pdf
cp $O/unit1_6ftL_frame_drawings_revB.pdf $O/unit1_6ftL_frame_preview_revB.png /workspace/unit1_cad_revB/
echo built
