@echo off
title ORANGEHRM PLAYWRIGHT TEST RUNNER - MISSION 05
echo =======================================================================
echo   KHOI DONG RUNNER VA DONG BO NHANH CHINH XAC CHO MISSION 05
echo =======================================================================
cd /d D:\Workspace\AI_Agents
echo [1/4] cd /d D:\Workspace\AI_Agents
git fetch origin
echo [2/4] git fetch origin thanh cong.
git checkout feature/QA-MISSION-05-bizlogic-data-integrity-e2e
echo [3/4] git checkout feature/QA-MISSION-05-bizlogic-data-integrity-e2e
git pull origin feature/QA-MISSION-05-bizlogic-data-integrity-e2e
echo [4/4] git pull origin feature/QA-MISSION-05-bizlogic-data-integrity-e2e
echo.
echo =======================================================================
echo   BAT DAU CHAY AUTO_CHAT_BRIDGE.PY CHO 35 TEST CASES
echo =======================================================================
python auto_chat_bridge.py
pause
