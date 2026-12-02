@echo off
title Launch AI Deepfake Detector (NeuralVerify)
echo ==========================================================================
echo  LAUNCHING AI DEEPFAKE DETECTOR (NEURALVERIFY)
echo ==========================================================================
cd /d "%~dp0ai deepfake dedctor\ai deepfake dedctor\image analysis"
echo Starting Forensic Server on http://127.0.0.1:5000 ...
python app.py
pause
