# Extensión P5-X: estado, procedimiento por corrida y pendientes

Nota de traspaso para retomar la campaña de la extensión (o el trabajo posterior) sin depender de una conversación anterior. El registro detallado de cada corrida está en `bitacora_campana.md`; el diseño, en `P5_Extension_Diseno.md` (v1.2). Si esta nota y la bitácora difieren, manda la bitácora.

## Estado al 2026-12-16 (campaña terminada)

| Día | K | Corridas | Resultado |
|---|---|---|---|
| 1 (14-12) | r12 cumple | VG, VD, VF | 3 válidas; VD intento 1 INV sin consumir N (desviación 6) |
| 2 (15-12) | r13 cumple | VL, VJ, VI | 3 válidas |
| 3 (16-12) | r14 cumple | VE, VH | 2 válidas |

- **Campaña completa: 8 de 8 máscaras válidas** (D, E, F, G, H, I, J, L), en `extension_corridas_validas.json`. H1x es evaluable (n ≥ 5). Lo que sigue es la sección «Después de la última corrida»; los procedimientos por corrida quedan como referencia.
- Versión vigente: **P5-X v1.2** (congelada el 14-12; SHA-256 en `estado.json`, `meta.P5X_congelada`). Archivos de corridas `P5Xv1.2_…`; K r12 y VG r1 con `Xv1.1`.
- Ventana de la campaña: hasta el 27-12-2026. Banco se desarma desde el 11-01-2027. Ventana horaria 07:30–18:00.
- Reintentos: N = 1 por corrida; un corte externo (P5 §7.1: banco sin energía y causa ajena identificada) no consume N, máx. 3.

## Reglas de trabajo con el autor (Jesús García)

- **El autor decide cada clasificación.** El agente revisa, propone y pregunta; registra y hace commit solo tras la confirmación, con la marca `[AUTOR, fecha]`.
- Commit solo cuando el autor lo pide. El agente no tiene credenciales: el autor hace push.
- `C-digos-Sistema-de-Control` y `paper-banco-prueba2026` son de solo lectura (no editar, no cambiar de rama). `banco-control-identificacion` (rama `campana-identificacion-p5`) es editable; el autor sincroniza desde el PC del laboratorio.
- No se calcula ninguna métrica de predicción con corridas de la extensión hasta la evaluación única final.

## Entorno de Python

El `.venv` de este repositorio no tiene numpy. Se usó, en solo lectura, el de otro repositorio:

```
P="../tesis-magister-joaquin-tobar/.venv/bin/python"   # desde la raíz de Articulo-Loreto
```

## Procedimiento por corrida V (VE, VH)

1. El autor corre en el laboratorio con `CORRIDA_P5 = "VE"` (o `"VH"`) y `REPLICA_P5 = "1"` en `main_control_rec.py`, y sincroniza `banco-control-identificacion`.
2. Ver qué llegó: `git log`, el `.meta.json` (versión, corrida, señales), los logs `logs_servidores/<prefijo>_*.log` y en `output.txt` las líneas `Inicio de la corrida`, `Fin de la corrida … 6000 s`, `Client stopped by user`, `AVISO Modbus`, `Modbus recuperado`, `ERROR EN EL LAZO`. Comparar el SHA-256 de `senales_p5/mascara_<X>.csv` del banco con `campana/senales/mascara_<X>.csv`.
3. `$P campana/validez_extension.py ../banco-control-identificacion/<part_1>.csv <X>`.
4. Proponer la clasificación al autor con V1–V4, caudal, corrientes y cualquier anomalía explicada. Normales y ya vistos en todas las corridas: el `TypeError` de apagado del servidor de válvulas; discrepancias de máscara en t = 0 y hasta ≈ 2.5 s después de una transición (retraso de muestreo); lecturas de corriente bajo 8 A durante ≈ 8 s tras cada encendido (subida del transmisor).
5. Tras la confirmación: copiar a `datos_campana/crudos/` el part_1, part_2, `.meta.json`, `output.txt` como `output_<corrida>_r1.txt` y los logs en `logs_servidores_<corrida>_r1/`; agregar la máscara a `extension_corridas_validas.json`; entrada en la bitácora con el mismo formato que las anteriores; commit.
6. Si la corrida se detiene: no analizar sus datos; describir causa y estado del banco; preguntar al autor si el banco perdió la energía y si hubo carga externa (§7.1); proponer la clasificación. Precedentes: desviación 5 (P5 v1.10 §7.3) y desviación 6 (P5-X v1.2 §8.1).

## Procedimiento para K (r14)

1. El autor corre `CORRIDA_P5 = "K"`, `REPLICA_P5 = "14"` y dicta o escribe las 8 lecturas DIN en `lecturas de sensores corrida K, réplica 14.txt` del banco.
2. Copiar a `crudos/` los archivos de la corrida, `output_K_r14.txt`, los logs en `logs_servidores_K_r14/` y la transcripción como `prueba K replica 14, <dd> <mm> <aaaa>.txt`.
3. Ampliar `range(3, 14)` a `range(3, 15)` (y el docstring) en `campana/transcribir_din_k.py` y correrlo.
4. `$P campana/validez_k.py 14`. Criterio: 8 de 8 dentro del 5 %. Comparar tensión, potencia y razón corriente/tensión con la K anterior.
5. Proponer, confirmar, registrar en la bitácora (nueva sección `## <fecha>` con el día de la extensión) y commit.

## Después de la última corrida (estado al 2026-12-16: todo lo delegable está hecho)

1. **Hecho.** Evaluación única con `campana/evaluar_extension.py` (SHA-256 `05bf88c3…`), resultado en `campana/resultados/extension.json`: V5x cumple, **H1x no concluyente** (ē −0.128 °C, límite superior +0.057 °C), **A1x sostenido**, E3x ρ +0.50 [−0.46, 0.98], E4x −0.596 °C [−0.933, −0.259]; sensibilidad con B y C no concluyente. **No volver a correrlo.** Detalle en la bitácora.
2. **Hecho.** Manuscrito: §3.5 redactada (Tabla 6 ampliada, Fig. 9 `figuras/F7_extension`, Fig. 10 `figuras/F8_E3x`, ambas con `campana/figuras_p7.py --extension`); §2.7, Fig. 1, Tabla 2 (desviación 6), §2.5 ¶4, §2.8, Tabla 3, Tabla S3; Discusión con el costo en grados, I4 e I5 exploratorias (decisión del autor del 16-12), puente al control con el signo del sesgo, L1, L2, L3 y rango de T amb; tercer caso en §1 ¶4.
3. **Hecho.** Tabla S1 con K r3–r14 (`tablas_p7.k_diarias()`).
4. **Hecho.** Trazabilidad regenerada (`P8_Trazabilidad.md`).
5. **Análisis descriptivos posteriores a los datos** (registrados en la bitácora del 16-12, sin umbral ni desenlace): aritmética del sesgo (0.94 → ≈ 0.64 °C) ya usada en la Discusión; métricas operacionales de los comandos y la válvula (`campana/metricas_comando.py`, `metricas_comando.json`), **aún no usadas en el artículo: decide el autor**. Descartados por el autor: ANOVA y descomposición de varianza.
6. **Pendiente del autor** (no delegable, P8 R13): §2.8, antes §2.9 (escribirla, omitirla o 2–3 oraciones; si se escribe, incluir la desviación 6), título, resumen, highlights, conclusiones, declaración de uso de IA, CRediT, financiamiento, conflicto de interés, tabla de nomenclatura. Con el resultado nuevo, el resumen y las conclusiones deben informar H1 = PAR y H1x no concluyente sin suavizar (R6).
7. Python: `../tesis-magister-joaquin-tobar/.venv/bin/python` para numpy y scipy; `/usr/bin/python3` para matplotlib (figuras). Compilación: `latexmk -pdf -outdir=build` en `manuscrito/`, y copiar `build/Paper_Loreto_Baima.pdf` a `manuscrito/` cuando el autor lo pida.
8. Estilo del manuscrito: inglés de EE. UU., sin referencias entre paréntesis a figuras o secciones, oraciones ≤ 40 palabras, sin punto y coma ni dos puntos en la prosa, cada umbral explicado donde aparece, «pre-specified» y nunca «pre-registered».
