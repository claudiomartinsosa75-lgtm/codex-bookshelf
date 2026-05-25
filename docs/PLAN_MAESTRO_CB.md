# Plan Maestro CB

## Vision

Codex Bookshelf debe convertirse en la memoria operativa de Codex: una forma local, privada y util de recuperar conversaciones, decisiones, archivos y contexto de trabajo anterior.

Promesa base:

```text
Recupera tu memoria de Codex, encuentra trabajo previo y usalo como contexto sin subir tu archivo privado.
```

La estrategia mantiene dos capas:

- **CB Base**: local-first, sin API, sin nube, instalable desde GitHub/ZIP, util para recuperar, buscar y crear contextos.
- **CB Pro**: capa opcional futura con OpenAI API para resumir, preguntar a varias conversaciones y generar inteligencia sobre la memoria.

## Corto Plazo: Beta Privada Funcional

Objetivo: conseguir que una persona externa instale CB y obtenga valor en menos de 10 minutos.

Duracion estimada: proximos dias / 1 semana.

### Prioridad 1: Paquete Beta Limpio

Resultado esperado: ZIP o repo privado que se pueda mandar a un tester.

Ya avanzado:

- Scaffold publico restaurado.
- ZIP beta creado.
- Instalador local creado.
- Guia GitHub/ZIP creada.
- Mensaje para tester creado.
- README ajustado para no prometer marketplace.
- CB actualizado con sesiones recientes.
- Sincronizacion diaria a las 18:00 instalada en nuestro entorno.

Pendiente:

- Probar instalacion desde cero en una carpeta limpia.
- Validar que el instalador registra bien el plugin en Codex Desktop.
- Confirmar si aparecen los prompts:
  - `Recover my Codex history`
  - `Search my Codex session library`
  - `Create a context pack`
- Limpiar duplicidades locales de CB en nuestro Codex.
- Revisar que el ZIP no contiene datos privados.
- Decidir si el primer tester recibe ZIP o repo privado.

### Prioridad 2: Primer Test Real

Resultado esperado: una persona externa completa el flujo sin ayuda.

Flujo que debe probar:

1. Descargar ZIP o repo.
2. Ejecutar instalador.
3. Reiniciar Codex Desktop.
4. Recuperar historial.
5. Buscar un tema real.
6. Crear context pack.
7. Continuar una tarea con ese contexto.

Metrica de exito:

- Instalacion + primer resultado util en menos de 10 minutos.
- El tester entiende que todo queda local.
- Encuentra al menos una conversacion util.
- No necesita ayuda en pasos basicos.
- Puede explicar cuando usaria CB otra vez.

Metrica de fallo:

- No se instala sin intervencion.
- No encuentra historial y el fallback no se entiende.
- El tester cree que se suben sus datos.
- El flujo de context pack no se entiende.
- La promesa no se percibe util.

### Prioridad 3: Correccion Post-Tester

Resultado esperado: una beta `0.1.1` mas solida.

Despues del primer tester:

- Crear issues con cada friccion.
- Priorizar instalacion, privacidad y claridad antes que funciones nuevas.
- Ajustar README, troubleshooting e instalador.
- Rehacer ZIP beta.
- Probar con segundo tester.

## Medio Plazo: GitHub Y Beta Tecnica

Objetivo: convertir CB en un proyecto distribuible, auditable y mantenible.

Duracion estimada: 2-6 semanas.

### Prioridad 1: Consolidar GitHub

Resultado esperado: repo ordenado para beta privada o publica tecnica.

Acciones:

- Crear repo GitHub para `codex-bookshelf`.
- Subir solo scaffold publico.
- Confirmar `.gitignore` contra datos privados.
- Anadir README tecnico-comercial.
- Anadir releases con ZIP limpio.
- Anadir issues iniciales:
  - install flow;
  - marketplace visibility;
  - context pack UX;
  - privacy scan;
  - multi-computer sync;
  - Windows clean profile test.
- Anadir roadmap publico.
- Anadir plantilla de bug report.
- Anadir plantilla de feedback tester.
- Anadir checklist de release.

### Prioridad 2: CI Y Privacidad

Resultado esperado: evitar publicar datos sensibles por error.

CI minimo:

- Python compile.
- Privacy scan.
- Verificar que no hay `bookshelf-output`, `data`, `library`, `logs`, `.env`, SQLite.
- Verificar que docs principales existen.
- Verificar que el ZIP beta se puede construir.

### Prioridad 3: Instalacion Mas Aburrida

Resultado esperado: el usuario tecnico instala sin pensar.

Mejoras:

- Script unico `install`.
- Mensajes de error claros.
- Deteccion de Python.
- Deteccion de Codex Home.
- Deteccion de sesiones.
- Comando de diagnostico.
- Modo demo si no hay historial local.
- Documentar "no aparece en Complementos" sin asustar.

### Prioridad 4: Workbench Beta

Resultado esperado: CB no solo busca, sino que se siente como cabina de memoria.

Mejoras:

- Vista clara de sesiones.
- Seleccion multiple.
- Context packs guardables.
- "Seguir en Codex".
- Artifacts: decision, tarea, prompt.
- Estado del bridge local.
- Mejor busqueda por proyecto/area.
- Hilos o historial del workbench.

### Prioridad 5: Multiordenador

Resultado esperado: CB funciona para usuarios con portatil/casa/oficina.

Mantener:

- Sync diario a las 18:00.
- Hub privado local/Drive.
- Documentacion de privacidad.

Mejorar:

- Instalador de tarea programada mas amigable.
- Verificacion de ultimo sync.
- Registro de equipos.
- Evitar duplicados.
- Aviso cuando una maquina no sincroniza.

## Largo Plazo: CB Pro E Inteligencia Sobre Memoria

Objetivo: pasar de biblioteca buscable a asistente de memoria inteligente.

Duracion estimada: despues de validar CB Base.

Regla principal:

CB Base debe seguir funcionando sin API, sin nube y sin coste. CB Pro sera opcional.

### Prioridad 1: OpenAI Developers Para CB Pro

Resultado esperado: API key segura y modulo opcional.

Funciones posibles:

- Preguntar a varias conversaciones.
- Resumir proyectos completos.
- Extraer decisiones.
- Extraer tareas pendientes.
- Detectar archivos clave.
- Crear contexto ejecutivo.
- Crear briefing de continuidad.
- Ranking semantico.
- "Que cambio desde la ultima vez".
- "Donde dejamos este proyecto".
- "Que conversaciones debo leer antes de seguir".

Condicion de privacidad:

- El usuario decide cuando enviar contexto a OpenAI.
- Mostrar que fragmentos se usaran.
- No subir el archivo completo por defecto.
- Modo local-first siempre disponible.
- Documentar claramente Base vs Pro.

### Prioridad 2: Producto Pro

Resultado esperado: CB Pro como capa de valor real, no como adorno de IA.

Promesa Pro:

```text
Pregunta a tu memoria de Codex y convierte meses de conversaciones en decisiones, proximos pasos y contexto listo para trabajar.
```

Casos de uso:

- "Resume todo lo que hicimos sobre CB."
- "Dime las decisiones abiertas de este proyecto."
- "Crea un plan de trabajo a partir de estas 12 conversaciones."
- "Encuentra contradicciones entre hilos."
- "Prepara el contexto para que otro Codex continue."
- "Saca entregables pendientes por cliente."

### Prioridad 3: Distribucion Publica

Resultado esperado: pasar de beta privada a beta tecnica publica.

Canales:

- GitHub.
- Post corto.
- Demo de 1 minuto.
- Comunidades de Codex/AI builders.
- Invitaciones directas a usuarios intensivos.
- Marketplace/Complementos si existe canal oficial o comunitario.

No prometer:

- "Esta en el marketplace" hasta que sea verdad.
- "Sin configuracion" hasta que sea verdad.
- "Privacidad total cifrada multiordenador" hasta que exista.

### Prioridad 4: Posible Modelo Comercial

Resultado esperado: no monetizar antes de validar valor.

Base:

- Gratis durante beta.
- Local-first.
- Busqueda, recuperacion, context packs basicos.

Pro futuro:

- API propia del usuario o plan Pro.
- Resumenes inteligentes.
- Preguntas multi-conversacion.
- Memoria de proyectos.
- Automatizaciones.
- Exportaciones profesionales.

Criterio para cobrar:

- 3-5 testers completan flujo.
- Al menos 2 recuperan trabajo util real.
- Al menos 1 vuelve al dia siguiente.
- Nadie reporta sorpresa de privacidad.
- Instalacion ya no requiere ayuda.

## Proxima Estacion Recomendada

La proxima estacion concreta es:

```text
Beta Publica Tecnica
```

Minuto 0-30:

- Revisar README como pagina de captacion.
- Verificar que guia tester, issue templates y post corto explican bien el flujo.
- Comprobar que el ZIP beta sigue limpio.

Minuto 30-60:

- Crear repo GitHub.
- Subir solo scaffold publico.
- Crear release `0.1.0-beta.1` con ZIP.
- Publicar post corto para encontrar 3-5 testers tecnicos.

Resultado esperado:

```text
CB deja de depender de conocer personalmente a alguien que use Codex; el proyecto queda preparado para captar testers desde GitHub/post y recoger feedback por issues.
```

Decision pendiente:

- Repo privado primero o publico tecnico directamente.
- Publicar post ahora o esperar a grabar demo de 1 minuto.

Recomendacion actual:

- GitHub primero, con release ZIP y issue templates.
- Publicar como beta tecnica honesta: local-first, Windows-first, no marketplace todavia.
- Grabar demo de 1 minuto antes de ampliar difusion, pero no bloquear la preparacion del repo.
