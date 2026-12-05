@echo off
chcp 65001 >nul
title AlgoJudge - 重启开发服务
node "%~dp0dev.mjs" restart
echo.
pause
