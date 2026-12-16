# Cambios

Las versiones anteriores a la 0.5.2 están descritas en el [README](README.md): ver
[Qué cambió en la v0.5.1](README.md#qué-cambió-en-la-v051) y
[Qué cambió en la v0.5.0](README.md#qué-cambió-en-la-v050).

## 0.5.2 — 2026-12-16

### Agregado
- Sección **Equipo**: botón en el encabezado que abre un panel con el equipo, la institución y
  los seis integrantes. Accesible con teclado (la × y Esc cierran; el foco vuelve al botón),
  con etiquetas ARIA y adaptada a celular.
- Paso final del recorrido guiado (el 15) que señala el botón «Equipo».
- `src/view/datos/equipo.json`: única fuente de los nombres. El README tiene la sección
  «Equipo» con la misma lista.
- Pruebas: `tests/test_equipo.py` y cuatro pruebas de interfaz (Playwright).

### Cambiado
- Pantallas de hasta 700 px: la cabecera pasa a tres filas y los paneles ocupan el ancho; la
  línea de tiempo oculta los saltos, las fechas, la rapidez y los selectores (antes los botones
  de la derecha quedaban fuera de la pantalla).
- `vercel.json`: `git.deploymentEnabled.main` pasa a `false`. Fusionar a `main` ya no despliega
  en Vercel (la cuenta llegó al límite del plan). La demo de Vercel sigue en la v0.5.1.
- `VERSION_APP` 0.5.1 → 0.5.2. El modelo no cambia (`pms-browniano-0.4.0`).
- El README escribía «Díaz» y «José Ángel»; ahora, como en el archivo del equipo, «Diaz» y
  «José Angel».
