# Seguimiento de LAB-003 · 14 de diciembre de 2026

Se preservan la [investigación inicial](RESULTADO.md) y las validaciones con sus 255 registros. Después de una pausa apareció una ampliación natural del historial. La consulta hasta A297 devolvió 263 filas v3. Se actualizaron exclusivamente A289, que tenía cinco minutos de precio, y A290 a A297. Mercado hasta las 12:43 UTC, ejecución en lectura consistente a las 12:45:20 UTC. Las demás fichas permanecen tal como estaban. Cada fila tiene sus dos fechas de corte. Las reglas y medianas de spread por símbolo permanecieron congeladas.

- [Visor completo privado](../../datos-privados/LAB-003/ext297/Auditorias-Cascada.html) con filtros, accesos a los tres ejemplos, cronología, trayectoria, tiempo en verde y etiqueta razonada.
- [CSV completo privado](../../datos-privados/LAB-003/ext297/episodios.csv) con 263 registros y 239 columnas. [Diccionario y reproducción](METODO.md).
- [Informe de nueve páginas](../../informes/Auditoria-Cascada-v3-LAB-003.pdf). La última página comprende el conjunto ampliado.

## Resultado acumulado

| Cobertura | Oportuna | Prematura | Tardía | Baja calidad | Indeterminada | Total |
|---|---:|---:|---:|---:|---:|---:|
| Completa | 121 | 51 | 8 | 51 | 0 | 231 |
| Parcial | 7 | 4 | 0 | 7 | 11 | 29 |
| Ancla discrepante | 0 | 0 | 0 | 0 | 3 | 3 |
| Total | 128 | 55 | 8 | 58 | 14 | 263 |

Se observan 249 trayectorias clasificables a 30 minutos. Quedan 262 episodios únicos al descontar una repetición o 248 únicos con clase determinada. Los 14 indeterminados incluyen once ventanas de menos de treinta minutos por cierre de divisas y tres anclas que difieren en más de un pip. La ejecución acumula 150 cerradas, tres abiertas, 56 intentos fallidos, 12 bloqueadas y 42 sin vínculo ni bloqueo. De las 56 fallidas, 55 figuran como terminadas por broker y 29 son oportunas según precio. Ninguna recibió una trayectoria ficticia de ejecución.

## Qué añade el bloque posterior

El 14 de diciembre es un solo día. Cinco de los nueve registros son del mismo par. Tres SELL de GBP/JPY se producen entre las 06:16 y las 06:36 COT. El saldo de esta ampliación no se interpreta como verificación estadística independiente. No se ajustó el modelo con estos sucesos.

Tres intentos fallidos completaron los dos cierres favorables antes del procesamiento. Solo uno volvió a cumplir el criterio en los diez minutos contados desde el cierre del tercer minuto. La ampliación conserva la distinción entre precio observable y ejecución efectiva.

[Detalle individual de uso local](../../datos-privados/LAB-003/expedientes/SEGUIMIENTO.md).

**Revisión.** Se repitió la ejecución sin servicios sobre los insumos congelados, en una carpeta aparte. Se compararon los CSV agregados y privados, los dos visores y el texto de las nueve páginas. Coincidieron. El recálculo de [verificar.py](verificar.py) también valida huellas de fuentes, correspondencia de IDs, etiquetas de los 249 casos y ausencia de asignaciones ficticias en fallidas.
