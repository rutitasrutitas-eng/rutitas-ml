# Maps — pendiente de definición

- **Estado:** `propuesto` / pendiente de decisión humana.
- **Fecha:** 2026-12-11.
- **Revisión documental:** `2026-12-11.2`.

> Este documento registra una incógnita. No selecciona proveedor, no define API,
> no crea contrato, no autoriza gasto y no asigna responsabilidades por
> inferencia.

## 1. Situación

El componente ML no tiene definido si necesita mapas, qué proveedor usaría, qué
API consumiría ni qué contrato expondría. Tampoco está definido si la integración
corresponde a Móvil, Backend o ML.

Maps no forma parte de D01–D18. No se le asigna un ID de decisión para no alterar
el registro existente. Cualquier decisión requiere autoridad humana y registro
propio.

## 2. Preguntas abiertas

1. ¿Qué necesidad de producto requiere mapas?
2. ¿Qué proveedor se usará: Google Maps, OpenStreetMap, Mapbox u otro?
3. ¿Cuál es el costo, licencia, atribución y límite de uso?
4. ¿Qué API o modalidad se usará: visualización, geocodificación, distancias,
   rutas u otra?
5. ¿Qué datos se enviarán y recibirán? ¿Hay datos personales o ubicaciones?
6. ¿Quién es el propietario de la integración: Móvil, Backend o ML?
7. ¿Qué contrato, versión, autenticación y errores se requieren?
8. ¿Qué fallback existe si el proveedor falla o agota cuota?
9. ¿Se permite caché? ¿Dónde y por cuánto tiempo?
10. ¿Cómo se prueba sin consumir cuotas de pago?

## 3. Restricciones conocidas

- Presupuesto $0 MXN; no se asume un free tier permanente.
- Sin Azure ni servicios de pago sin autorización humana expresa.
- Sin datos personales ni ubicaciones reales en el repositorio.
- Sin contrato inventado.
- Sin credenciales en el repositorio.

## 4. Impacto de esperar

- No se pueden definir features basadas en distancias, rutas o geocodificación.
- No se puede cerrar el contrato ML–Backend si Maps forma parte de la respuesta.
- No se puede implementar visualización ni integración de mapas.
- No se puede estimar costo ni licencia.

## 5. Próximo paso

Obtener una decisión humana sobre proveedor, API, contrato, costo, licencia y
propietario. Después: registrar ADR, contrato y criterios de prueba. Mientras
tanto, ML no asume ninguna decisión de Maps.

> Revisión documental: 2026-12-11.2 · Motivo: Maps pendiente de decisión humana · Estado: `propuesto` · Ver `memoria.md`.
