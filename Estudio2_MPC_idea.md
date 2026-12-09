# Idea: Estudio 2, desempeño en lazo cerrado con MPC

**Estado: idea registrada, sin empezar** `[AUTOR, 2026-12-09]`. Se retoma después de P7 del Estudio 1. Nada de este archivo es diseño congelado: si se hace, sigue su propio ciclo de la metodología (hipótesis nueva y P5 congelado antes de medir).

## Por qué

- El Estudio 1 (campaña P5 v1.11, cerrada el 2026-12-09) solo evaluó error de predicción a 1000 s. Su límite más visible es **L1**: C0 no se probó en desempeño de control en lazo cerrado, que es el uso previsto del modelo.
- C0 quedó **PAR**: sostenido con la máscara C, no concluyente con la B, a 0.02 °C del margen. Lo que más le importaría a un lector de control es si esa diferencia de predicción entre el modelo suave y el PRBS **importa en control**.
- El autor duda de que la novedad del Estudio 1 alcance para publicar. Entre las opciones discutidas el 2026-12-09, esta es la que más sube novedad e impacto. La alternativa más acotada era repetir C0 sobre 8–10 realizaciones de nubes. Falta definir la revista objetivo, de preferencia con el director.

## Qué

Usar el **bilineal-suave** y el **bilineal-PRBS** congelados del Estudio 1 dentro del **mismo MPC** y comparar el seguimiento de T4 bajo nubes en el banco. Opcional: el FOPDT-PRBS como tercer modelo, que sería el análogo de C1 en lazo cerrado.

## Condiciones (para que no reste credibilidad al Estudio 1)

1. El Estudio 1 queda tal cual: C0 PAR con L3; C1, C3 y C7 sostenidos; C4 no evaluable. Los datos nuevos no se mezclan con los de la campaña ni se usan para reevaluar C0.
2. Hipótesis nueva (H1) con su propio ciclo P0–P6: matriz, réplicas, métrica y regla de desenlace **congeladas antes de adquirir**.
3. Motivación declarada como diseño secuencial: el Estudio 1 dejó abierta la pregunta de control (L1).

## Preguntas abiertas (para P0/P5 del Estudio 2)

- **MPC:**
  - formulación con el modelo bilineal (no lineal en ṁ): NMPC o linealización sucesiva;
  - horizonte de predicción (¿1000 s, coherente con H?);
  - restricciones del Estudio 1: 200–400 L/h y tasa ≤ 2 L/h·s;
  - tiempo de cómputo frente a Ts = 2.2 s.
- **Implementación:**
  - el código de campaña vive en `banco-control-identificacion` (rama `campana-identificacion-p5`, editable);
  - `C-digos-Sistema-de-Control` es de solo lectura;
  - hay que decidir dónde y cómo corre el MPC (PC del laboratorio, Windows).
- **Sintonía:** el mismo procedimiento y los mismos pesos para los modelos comparados (paridad, como PA3 del Estudio 1).
- **Métrica:** por ejemplo, RMSE o IAE del error de seguimiento de T4, esfuerzo de control (variación del caudal), violaciones de restricciones. Hay que fijar una métrica primaria y un margen de no inferioridad, como en C0.
- **Condiciones de prueba:**
  - consigna de T4;
  - máscaras de nubes, nuevas o B y C del Estudio 1;
  - réplicas, a dimensionar con los σ observados en el Estudio 1;
  - alternancia de orden entre modelos y días.
- **Banco:**
  - mantener el cableado de la v1.10 (una resistencia por circuito) y la K diaria;
  - los modelos se identificaron con el cableado de la v1.7 (Q se mide en cada muestra, así que no cambia el modelo, pero hay que declararlo).
- **Costo estimado:**
  - implementación y sintonía del MPC;
  - más los días de laboratorio, según la matriz: con 2 modelos × 2–3 condiciones × 3 réplicas, ≈ 12–18 corridas.

## Historial

| Fecha | Cambio |
| --- | --- |
| 2026-12-09 | Idea registrada tras el cierre de P6 del Estudio 1; el autor prefiere esta opción (B) frente a repetir C0 con más nubes (A). Se retoma después de P7 |
