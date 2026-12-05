@echo off
chcp 65001 >nul
title AlgoJudge - 停止开发服务
node "%~dp0dev.mjs" stop
echo.
pause
