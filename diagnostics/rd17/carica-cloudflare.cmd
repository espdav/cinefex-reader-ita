@echo off
chcp 65001 >nul
title Carica archivio su Cloudflare
where node >nul 2>nul
if errorlevel 1 (
  echo Manca Node.js. Installa la versione LTS da https://nodejs.org e riapri questo file.
  pause
  exit /b 1
)
node -e "const [a,b]=process.versions.node.split(String.fromCharCode(46)).map(Number);process.exit(a*100+b<2219?1:0)"
if errorlevel 1 (
  echo Node.js e' troppo vecchio. Installa la versione LTS da https://nodejs.org e riapri questo file.
  pause
  exit /b 1
)
node "%~dp0carica-cloudflare.mjs"
pause
