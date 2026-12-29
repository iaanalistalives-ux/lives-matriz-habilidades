# CLAUDE.md — Matriz de habilidades (lives-matriz-habilidades)

Las reglas generales de trabajo están en el repo privado `lives-instrucciones` (CLAUDE.md). Este archivo solo describe esta herramienta.

## Qué hace
`index.html` (pedido de Christian, 22/12/2026; parte de la «Matriz de habilidades de los mecánicos» de Ingeniería). Una matriz por área (centro de costo): colaboradores en filas, habilidades en columnas, nivel 0 a 5. La primera es Mecánica.
- **Pestañas:** una por grupo de habilidades (Mecánica: Máquinas básicas y Máquinas especiales), Cobertura e Historial. Colores del PDF: –/0 gris, 1–2 rosado, 3 ámbar, 4 verde claro, 5 verde; «R» = renunció.
- **Total** = suma de los niveles de un evaluador. **Prom.** = promedio de los totales; sale solo si ya evaluaron todos los evaluadores del grupo. Las habilidades «sabe / no sabe» (Embudos) no suman. «–» cuenta como 0; «·» = sin evaluar.
- **Cobertura** (solo activos): domina = promedio de sus evaluadores ≥ `NIVEL_DOMINA` (4, criterio propuesto por Claude: 4 = Bueno); en «sabe / no sabe», todos dicen que sabe.
- **Sin tarjetas de KPI** (decisión de Christian, 29/12/2026): es una matriz; lo que decían está en Cobertura.
- **Evaluar:** botón o tocando una celda; fijo arriba (persona, evaluador, fecha), pestañas por grupo, notas precargadas con las últimas. Cada evaluación se guarda completa con fecha; la matriz usa la más reciente de cada evaluador. Se anula con motivo, nunca se borra.
- **Personal automático (Christian, 29/12/2026; `Mh03`):** cada área muestra sola a todo su personal del padrón; solo hay que definir las habilidades. Sin habilidades, la pantalla lista al personal con el botón «Definir habilidades». Función `mh_personas(área)` = padrón del área, menos los quitados, más los agregados de otra área. Directorio y las gerencias (700, 900 a 903) están ocultas (`mh_areas.activo` = no) por decisión de Christian. En Mecánica quedan fuera 4 que no estaban en la matriz de Ingeniería.
- **Colaboradores (excepciones):** agregar a alguien de otra área, marcar renuncia, volver a activo, quitar. **Habilidades:** evaluadores, grupos y habilidades del área. **Encargados:** solo Christian y SISTEMAS.
- Franja de título propia (`mhBanda`; fondo verde igual al de Cambio de estilo desde el 29/12/2026), se quita al entregar a Sistemas. Excel con `window.LS_XLS`.

## Base de datos (Supabase lives-datos) — prefijo `mh_`
Registros `Mh01` (base), `Mh02` (padrón y Mecánica), `BT36` (botones). Tablas cerradas; única puerta `mh_api(p_accion, p)`.
- `mh_areas` (código = centro de costo), `mh_colaboradores` (código = código de trabajador en MAYÚSCULAS), `mh_integrantes` (solo excepciones: activo sí = agregado, no = quitado), `mh_encargados`, `mh_evaluadores` (EVR-), `mh_grupos` (GRH-), `mh_grupo_evaluadores`, `mh_habilidades` (HAB-), `mh_evaluaciones` (EVH-), `mh_notas`, `mh_parametros`, `mh_carga_espera`.
- Lectura: `inicio`, `matriz`, `historial`, `colaboradores`. Escritura: `evaluar`, `evaluacion_anular`, `integrante_agregar`, `integrante_quitar`, `colaborador_estado`, `habilidad_guardar`, `grupo_guardar`, `evaluador_guardar`, `encargado_agregar`, `encargado_quitar`.
- **Padrón** (entra en «actualiza reportes» desde el 29/12/2026, solo para esta matriz): `carga/cargar_padron.py` lee el Excel «Vacaciones del personal · Todos los trabajadores» (solo código, nombre, centro de costo, ocupación e ingreso) y Claude lo aplica con `mh_cargar_padron(id)`. No borra ni da de baja: dice quiénes ya no vienen, para confirmar con Christian.
- No comparte tablas con Cambio de estilo (`cest_personas`): marcar una renuncia aquí NO cambia nada allá.

## Quién puede registrar
`mh_puede(usuario, área)`: Christian y SISTEMAS siempre; Rodrigo solo ve; sin usuario no se guarda. En pruebas registra cualquiera que se identifique (`REGISTRO_LIBRE` = SI). Cuando Christian lo diga, `LIMITE_AREA` = SI: cada encargado ve y registra solo su área.
A Sistemas: `mh_puede` y `mh_ve` son las piezas que reemplazan con su seguridad; son notas de personas, en SQL Server se exige usuario para abrir y leer.

## Botones por persona
MHAB-VER (pantalla), MHAB-EVA, MHAB-COL, MHAB-HAB, MHAB-ENC, MHAB-COB, MHAB-HIS, MHAB-ANU, MHAB-XLS. Nacen apagados.

## Por confirmar
Usuario del portal del encargado de Mecánica; fecha de salida de los que renunciaron; encargados de las demás áreas.
