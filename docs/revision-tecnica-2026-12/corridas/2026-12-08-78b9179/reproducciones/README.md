# Reproducciones

Guiones con los que se comprobaron los hallazgos marcados como «reproducido». Se guardan como `.txt`
para que no entren en el lint del proyecto. Los de Identidad, Banco, Actividad Evaluativa, Analytics, Transversal y Aplicación corren **solo** contra una base
descartable terminada en `_test` y ya migrada:

```bash
DATABASE_URL=<base _test> EMAIL_MODO=consola PYTHONPATH=. .venv/bin/python <guion>.py
```
