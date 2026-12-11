@echo off
setlocal
cd /d "%~dp0"

call conda activate cabify-ds
if errorlevel 1 (
    echo No pude activar el entorno cabify-ds. Crealo con los pasos del README.
    exit /b 1
)

for %%N in (02_limpieza_EDA 03_modelo_costos 04_montecarlo 05_scoring 06_prediccion_precios) do (
    echo.
    echo === Ejecutando notebooks\%%N.ipynb ===
    jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 "notebooks\%%N.ipynb"
    if errorlevel 1 (
        echo Fallo notebooks\%%N.ipynb. Corto el pipeline aca.
        exit /b 1
    )
)

echo.
echo === Corriendo los tests ===
python -m pytest -q
if errorlevel 1 exit /b 1

echo.
echo Pipeline completo. El CSV del dashboard se actualizo solo desde el notebook 02.
endlocal
