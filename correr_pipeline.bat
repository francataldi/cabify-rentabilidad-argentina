@echo off
setlocal
cd /d "%~dp0"

rem Activa cabify-ds sin depender de "conda init": primero el activate.bat de Anaconda, si no, conda.
if exist "%USERPROFILE%\anaconda3\Scripts\activate.bat" (
    call "%USERPROFILE%\anaconda3\Scripts\activate.bat" cabify-ds
) else (
    call conda activate cabify-ds
)
python -c "import sys; sys.exit(0 if sys.prefix.lower().endswith('cabify-ds') else 1)"
if errorlevel 1 (
    echo No pude activar el entorno cabify-ds. Crealo con los pasos del README.
    pause
    exit /b 1
)

rem Kernel propio para que los notebooks corran con el Python de cabify-ds y no con el de Anaconda base.
python -m ipykernel install --user --name cabify-ds --display-name cabify-ds >nul
if errorlevel 1 (
    echo No pude registrar el kernel cabify-ds. Instala ipykernel con: pip install -r requirements.txt
    pause
    exit /b 1
)

set PASO=0
for %%N in (02_limpieza_EDA 03_modelo_costos 04_montecarlo 05_scoring 06_prediccion_precios) do (
    call :notebook %%N
    if errorlevel 1 (
        pause
        exit /b 1
    )
)

echo.
echo === Paso 6 de 6: tests ===
python -m pytest -q
if errorlevel 1 (
    echo Fallaron los tests.
    pause
    exit /b 1
)

echo.
echo Pipeline completo. El CSV del dashboard se actualizo solo desde el notebook 02.
pause
endlocal
exit /b 0

:notebook
set /a PASO+=1
echo.
echo === Paso %PASO% de 6: notebooks\%1.ipynb ===
python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=cabify-ds "notebooks\%1.ipynb"
if errorlevel 1 (
    echo Fallo notebooks\%1.ipynb. Corto el pipeline aca.
    exit /b 1
)
exit /b 0
